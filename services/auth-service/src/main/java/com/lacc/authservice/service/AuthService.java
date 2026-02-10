package com.lacc.authservice.service;

import com.lacc.authservice.domain.Role;
import com.lacc.authservice.domain.User;
import com.lacc.authservice.dto.AuthDto;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.lacc.authservice.mapper.UserMapper;
import com.lacc.authservice.security.JwtUtils;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.http.HttpStatus;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtils jwtUtils;

    @Transactional
    public AuthDto.AuthResponse register(AuthDto.RegisterRequest request) {
        User existing = userMapper.selectOne(
                new LambdaQueryWrapper<User>().eq(User::getPhone, request.getPhone())
        );
        if (existing != null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Phone already registered");
        }

        Role role = Role.USER;
        if (request.getRole() != null) {
            try {
                role = Role.valueOf(request.getRole().toUpperCase());
            } catch (IllegalArgumentException e) {
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid role");
            }
        }

        User user = User.builder()
                .name(request.getName())
                .phone(request.getPhone())
                .email(request.getEmail())
                .hashedPassword(passwordEncoder.encode(request.getPassword()))
                .role(role)
                .isActive(true)
                .build();

        userMapper.insert(user);

        String token = jwtUtils.generateToken(user.getId(), user.getPhone(), user.getRole().name());

        return AuthDto.AuthResponse.builder()
                .token(token)
                .user(toUserInfo(user))
                .build();
    }

    public AuthDto.AuthResponse login(AuthDto.LoginRequest request) {
        LambdaQueryWrapper<User> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(User::getPhone, request.getUsername())
                .or()
                .eq(User::getEmail, request.getUsername());
        User user = userMapper.selectOne(wrapper);
        if (user == null) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid credentials");
        }

        if (!passwordEncoder.matches(request.getPassword(), user.getHashedPassword())) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid credentials");
        }

        if (!user.isActive()) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Account disabled");
        }

        String token = jwtUtils.generateToken(user.getId(), user.getPhone(), user.getRole().name());

        return AuthDto.AuthResponse.builder()
                .token(token)
                .user(toUserInfo(user))
                .build();
    }

    private AuthDto.UserInfo toUserInfo(User user) {
        return AuthDto.UserInfo.builder()
                .id(user.getId())
                .name(user.getName())
                .phone(user.getPhone())
                .email(user.getEmail())
                .role(user.getRole().name())
                .build();
    }
}

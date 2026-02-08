import { post, get } from '@/utils/request';

export interface LoginRequest {
    phone: string;
    password?: string;
    code?: string; // 验证码
}

export interface User {
    id: number;
    name: string;
    phone: string;
    email?: string;
    is_active: boolean;
    created_at: string;
}

export interface LoginResponse {
    token: string;
    user: User;
}

/**
 * 手机号登录
 */
export function login(data: LoginRequest): Promise<LoginResponse> {
    return post<LoginResponse>('/auth/login', data);
}

/**
 * 获取用户信息
 */
export function getUserInfo(): Promise<User> {
    return get<User>('/auth/me', undefined, true);
}

/**
 * 退出登录
 */
export function logout(): Promise<void> {
    uni.removeStorageSync('token');
    uni.removeStorageSync('userInfo');
    return Promise.resolve();
}

/**
 * 检查登录状态
 */
export function isLoggedIn(): boolean {
    return !!uni.getStorageSync('token');
}

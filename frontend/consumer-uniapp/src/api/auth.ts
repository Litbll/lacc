import { post, get } from '@/utils/request';

export interface LoginRequest {
    phone: string;
    password?: string;
    code?: string;
}

export interface RegisterRequest {
    name: string;
    phone: string;
    password: string;
    email?: string;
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

export function login(data: LoginRequest): Promise<LoginResponse> {
    return post<LoginResponse>('/auth/user/login', data);
}

export function register(data: RegisterRequest): Promise<LoginResponse> {
    return post<LoginResponse>('/auth/user/register', data);
}

export function getUserInfo(): Promise<User> {
    return get<User>('/auth/user/me', undefined, true);
}

export function logout(): Promise<void> {
    uni.removeStorageSync('token');
    uni.removeStorageSync('userInfo');
    return Promise.resolve();
}

export function isLoggedIn(): boolean {
    return !!uni.getStorageSync('token');
}

import { get } from '@/utils/request';

export interface Product {
    id: number;
    name: string;
    category: string;
    price: number;
    stock: number;
    cold_chain_type: string;
    rating: number;
    sales: number;
    description: string;
    image_url?: string;
    created_at: string;
    updated_at: string;
    // UI display properties
    color?: string;
    emoji?: string;
    subtitle?: string;
    isNew?: boolean;
}

/**
 * 获取商品列表
 */
export function getProducts(params?: { category?: string; keyword?: string }): Promise<Product[]> {
    return get<Product[]>('/products', params);
}

/**
 * 获取商品详情
 */
export function getProductById(id: number): Promise<Product> {
    return get<Product>(`/products/${id}`);
}

/**
 * 获取分类列表
 */
export function getCategories(): Promise<string[]> {
    return get<string[]>('/products/categories');
}

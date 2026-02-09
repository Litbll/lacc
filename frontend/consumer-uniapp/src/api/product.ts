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
    color?: string;
    emoji?: string;
    subtitle?: string;
    isNew?: boolean;
}

export interface ProductCategory {
    id: number | null;
    code: string;
    name: string;
}

export function getProducts(params?: { category?: string; keyword?: string }): Promise<Product[]> {
    const query = {
        category: params?.category,
        search: params?.keyword,
    };
    return get<Product[]>('/products/list', query);
}

export function getProductById(id: number): Promise<Product> {
    return get<Product>(`/products/${id}`);
}

export function getCategories(): Promise<ProductCategory[]> {
    return get<ProductCategory[]>('/products/categories');
}

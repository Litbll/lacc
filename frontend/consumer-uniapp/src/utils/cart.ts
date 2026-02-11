/**
 * 购物车管理工具
 * 使用 uni.storage 进行本地持久化
 */

import type { Product } from '@/api/product';

export interface CartItem {
    product: Product;
    quantity: number;
    selected: boolean;
}

const CART_KEY = 'shopping_cart';

function getCurrentUserId(): string | null {
    const userInfo = uni.getStorageSync('userInfo');
    const userId = userInfo?.id ?? userInfo?.user_id ?? userInfo?.userId;
    if (userId === undefined || userId === null || userId === '') return null;
    return String(userId);
}

function getCartStorageKey(): string {
    const userId = getCurrentUserId();
    return userId ? `${CART_KEY}:user:${userId}` : `${CART_KEY}:guest`;
}

function normalizeCart(value: any): CartItem[] {
    return Array.isArray(value) ? value : [];
}

/**
 * 获取购物车
 */
export function getCart(): CartItem[] {
    const key = getCartStorageKey();
    const cart = normalizeCart(uni.getStorageSync(key));
    if (cart.length) return cart;

    const legacy = normalizeCart(uni.getStorageSync(CART_KEY));
    if (legacy.length) {
        uni.setStorageSync(key, legacy);
        if (key !== CART_KEY) {
            uni.removeStorageSync(CART_KEY);
        }
        return legacy;
    }

    return [];
}

/**
 * 兼容旧代码：获取购物车条目
 */
export function getCartItems(): CartItem[] {
    return getCart();
}

/**
 * 保存购物车
 */
function saveCart(cart: CartItem[]): void {
    const key = getCartStorageKey();
    uni.setStorageSync(key, cart);
}

/**
 * 添加商品到购物车
 */
export function addToCart(product: Product, quantity = 1): void {
    const cart = getCart();
    const existingItem = cart.find(item => item.product.id === product.id);

    if (existingItem) {
        existingItem.quantity += quantity;
    } else {
        cart.push({
            product,
            quantity,
            selected: true
        });
    }

    saveCart(cart);
    uni.showToast({ title: '已加入购物车', icon: 'success' });
}

/**
 * 从购物车移除商品
 */
export function removeFromCart(productId: number): void {
    let cart = getCart();
    cart = cart.filter(item => item.product.id !== productId);
    saveCart(cart);
}

/**
 * 更新商品数量
 */
export function updateQuantity(productId: number, quantity: number): void {
    const cart = getCart();
    const item = cart.find(item => item.product.id === productId);

    if (item) {
        if (quantity <= 0) {
            removeFromCart(productId);
        } else {
            item.quantity = quantity;
            saveCart(cart);
        }
    }
}

/**
 * 切换商品选中状态
 */
export function toggleSelect(productId: number): void {
    const cart = getCart();
    const item = cart.find(item => item.product.id === productId);

    if (item) {
        item.selected = !item.selected;
        saveCart(cart);
    }
}

/**
 * 全选/取消全选
 */
export function toggleSelectAll(selected: boolean): void {
    const cart = getCart();
    cart.forEach(item => item.selected = selected);
    saveCart(cart);
}

/**
 * 获取选中的商品
 */
export function getSelectedItems(): CartItem[] {
    return getCart().filter(item => item.selected);
}

/**
 * 计算总价
 */
export function getTotalPrice(): number {
    const selectedItems = getSelectedItems();
    return selectedItems.reduce((total, item) => {
        return total + item.product.price * item.quantity;
    }, 0);
}

/**
 * 清空购物车
 */
export function clearCart(): void {
    saveCart([]);
}

/**
 * 获取购物车商品数量
 */
export function getCartCount(): number {
    const cart = getCart();
    return cart.reduce((count, item) => count + item.quantity, 0);
}

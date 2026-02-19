import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { request } from '../utils/request'
import { useUserStore } from './user'

interface CartItem {
    product_id: number
    name: string
    image_url: string | null
    stock: number
    quantity: number
    unit_price: number
    checked: boolean
}

export const useCartStore = defineStore('cart', () => {
    const items = ref<CartItem[]>([])
    const loading = ref(false)

    const checkedItems = computed(() => items.value.filter((i) => i.checked && i.stock > 0))
    const totalPrice = computed(() =>
        checkedItems.value.reduce((sum, i) => sum + i.unit_price * i.quantity, 0)
    )
    const totalCount = computed(() => items.value.length)
    const checkedCount = computed(() => checkedItems.value.length)
    const allChecked = computed(() => {
        const available = items.value.filter((i) => i.stock > 0)
        return available.length > 0 && available.every((i) => i.checked)
    })

    async function fetchCart() {
        loading.value = true
        try {
            const res: any = await request({ url: '/cart', showError: false })
            const serverItems: any[] = res.data?.items || []
            // Restore checked state from local storage
            const saved: number[] = JSON.parse(uni.getStorageSync('cart_checked') || '[]')
            items.value = serverItems.map((i: any) => ({
                product_id: i.product_id,
                name: i.name,
                image_url: i.image_url,
                stock: i.stock,
                quantity: i.quantity,
                unit_price: i.unit_price,
                checked: saved.length ? saved.includes(i.product_id) : i.stock > 0,
            }))
        } catch {
            // silent
        } finally {
            loading.value = false
        }
    }

    async function addToCart(productId: number, quantity: number = 1) {
        const userStore = useUserStore()
        if (!userStore.userInfo?.id) {
            uni.navigateTo({ url: '/pages/login/login' })
            return
        }
        await request({
            url: '/cart/add',
            method: 'POST',
            data: {
                user_id: userStore.userInfo.id,
                product_id: productId,
                quantity
            },
        })
        uni.showToast({ title: '已加入购物车', icon: 'success' })
    }

    async function updateQuantity(productId: number, quantity: number) {
        await request({
            url: '/cart/update',
            method: 'PUT',
            data: { product_id: productId, quantity },
        })
        const item = items.value.find((i) => i.product_id === productId)
        if (item) item.quantity = quantity
    }

    async function removeItem(productId: number) {
        await request({
            url: '/cart/remove',
            method: 'DELETE',
            data: { product_id: productId },
        })
        items.value = items.value.filter((i) => i.product_id !== productId)
    }

    async function clearCart() {
        await request({ url: '/cart/clear', method: 'DELETE' })
        items.value = []
    }

    function toggleCheck(productId: number) {
        const item = items.value.find((i) => i.product_id === productId)
        if (item && item.stock > 0) {
            item.checked = !item.checked
            saveCheckedState()
        }
    }

    function toggleAll() {
        const available = items.value.filter((i) => i.stock > 0)
        const allC = available.every((i) => i.checked)
        available.forEach((i) => (i.checked = !allC))
        saveCheckedState()
    }

    function saveCheckedState() {
        const ids = items.value.filter((i) => i.checked).map((i) => i.product_id)
        uni.setStorageSync('cart_checked', JSON.stringify(ids))
    }

    return {
        items, loading, checkedItems, totalPrice, totalCount, checkedCount, allChecked,
        fetchCart, addToCart, updateQuantity, removeItem, clearCart, toggleCheck, toggleAll,
    }
})

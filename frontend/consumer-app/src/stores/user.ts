import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { request, setToken, clearToken, getToken } from '../utils/request'

interface UserInfo {
    id: number
    name: string
    phone: string
    email?: string
    is_active: boolean
    created_at: string
    updated_at: string
}

interface UserSummary {
    balance: number
    coupons: number
    points: number
    order_counts: Record<string, number>
    total_orders: number
}

export const useUserStore = defineStore('user', () => {
    const token = ref('')
    const userInfo = ref<UserInfo | null>(null)
    const summary = ref<UserSummary | null>(null)

    const isLoggedIn = computed(() => !!token.value)

    function loadFromStorage() {
        token.value = getToken()
    }

    async function register(name: string, phone: string, password: string) {
        const res: any = await request({
            url: '/auth/user/register',
            method: 'POST',
            data: { name, phone, password },
            skipToken: true,
        })
        token.value = res.data.token
        userInfo.value = res.data.user
        setToken(res.data.token)
        return res
    }

    async function login(phone: string, password: string) {
        const res: any = await request({
            url: '/auth/user/login',
            method: 'POST',
            data: { phone, password },
            skipToken: true,
        })
        token.value = res.data.token
        userInfo.value = res.data.user
        setToken(res.data.token)
        return res
    }

    async function fetchUserInfo() {
        if (!token.value) return
        const res: any = await request({ url: '/auth/user/me' })
        userInfo.value = res.data
    }

    async function fetchSummary() {
        if (!token.value) return
        const res: any = await request({ url: '/users/me/summary' })
        summary.value = res.data
    }

    function logout() {
        token.value = ''
        userInfo.value = null
        summary.value = null
        clearToken()
        uni.removeStorageSync('cart_checked')
    }

    function requireLogin(): boolean {
        if (isLoggedIn.value) return true
        uni.navigateTo({ url: '/pages/login/login' })
        return false
    }

    return {
        token, userInfo, summary, isLoggedIn,
        loadFromStorage, register, login, fetchUserInfo, fetchSummary, logout, requireLogin,
    }
})

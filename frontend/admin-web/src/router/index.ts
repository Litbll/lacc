import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

import { installGuards } from './installGuards'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/modules/auth/views/LoginView.vue'),
    meta: { public: true },
  },
  {
    path: '/',
    component: () => import('@/layouts/AdminLayout.vue'),
    children: [
      { path: '', redirect: '/dashboard' },
      {
        path: 'dashboard',
        name: 'dashboard',
        component: () => import('@/modules/dashboard/views/DashboardView.vue'),
        meta: { title: '仪表盘', icon: 'DataLine' },
      },
      {
        path: 'orders',
        name: 'orders',
        component: () => import('@/modules/orders/views/OrderListView.vue'),
        meta: { title: '订单中心', icon: 'List' },
      },
      {
        path: 'orders/:id',
        name: 'orderDetail',
        component: () => import('@/modules/orders/views/OrderDetailView.vue'),
        meta: { title: '订单详情', hidden: true },
      },
      {
        path: 'products',
        name: 'products',
        component: () => import('@/modules/products/views/ProductListView.vue'),
        meta: { title: '商品管理', icon: 'Goods' },
      },
      {
        path: 'delivery-points',
        name: 'deliveryPoints',
        component: () => import('@/modules/delivery-points/views/DeliveryPointListView.vue'),
        meta: { title: '配送点管理', icon: 'OfficeBuilding' },
      },
      {
        path: 'inventory',
        name: 'inventory',
        component: () => import('@/modules/inventory/views/InventoryView.vue'),
        meta: { title: '库存系统', icon: 'Box' },
      },
      {
        path: 'drones',
        name: 'drones',
        component: () => import('@/modules/drones/views/DroneListView.vue'),
        meta: { title: '无人机中心', icon: 'Promotion' },
      },
      {
        path: 'drones/monitor',
        name: 'droneMonitor',
        component: () => import('@/modules/drones/views/DroneMonitorView.vue'),
        meta: { title: '全域监控', icon: 'Platform' },
      },
      {
        path: 'drones/:id',
        name: 'droneDetail',
        component: () => import('@/modules/drones/views/DroneDetailView.vue'),
        meta: { title: '无人机详情', hidden: true },
      },
      {
        path: 'alerts',
        name: 'alerts',
        component: () => import('@/modules/alerts/views/AlertListView.vue'),
        meta: { title: '告警中心', icon: 'Warning' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

function isDynamicImportError(err: unknown) {
  const message = err instanceof Error ? err.message : String(err)
  return (
    /Failed to fetch dynamically imported module/i.test(message) ||
    /Importing a module script failed/i.test(message) ||
    /Loading chunk/i.test(message)
  )
}

router.onError((err) => {
  console.error('[router] onError:', err)
  if (isDynamicImportError(err)) {
    window.location.reload()
  }
})

installGuards(router)

export default router

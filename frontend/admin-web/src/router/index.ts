import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

import { installGuards } from './installGuards'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/modules/auth/views/LoginView.vue'),
    meta: { title: '登录', public: true },
  },
  {
    path: '/',
    component: () => import('@/layouts/AdminLayout.vue'),
    children: [
      { path: '', redirect: '/dashboard', meta: { hidden: true } },
      {
        path: 'dashboard',
        name: 'dashboard',
        component: () => import('@/modules/dashboard/views/DashboardView.vue'),
        meta: { title: '仪表盘', icon: 'DataLine', permission: 'dashboard:read' },
      },
      {
        path: 'orders',
        name: 'orders',
        component: () => import('@/modules/orders/views/OrderListView.vue'),
        meta: { title: '订单中心', icon: 'List', permission: 'order:read' },
      },
      {
        path: 'orders/:id',
        name: 'orderDetail',
        component: () => import('@/modules/orders/views/OrderDetailView.vue'),
        meta: { title: '订单详情', hidden: true, permission: 'order:read' },
      },
      {
        path: 'products',
        name: 'products',
        component: () => import('@/modules/products/views/ProductListView.vue'),
        meta: {
          title: '商品管理',
          icon: 'Goods',
          permission: ['product:read', 'product:create', 'product:update', 'product:delete', 'product:import'],
        },
      },
      {
        path: 'product-categories',
        name: 'productCategories',
        component: () => import('@/modules/products/views/ProductCategoryView.vue'),
        meta: { title: '分类管理', icon: 'CollectionTag', permission: 'product-category:manage' },
      },
      {
        path: 'delivery-points',
        name: 'deliveryPoints',
        component: () => import('@/modules/delivery-points/views/DeliveryPointListView.vue'),
        meta: { title: '配送点管理', icon: 'OfficeBuilding', permission: 'delivery-point:manage' },
      },
      {
        path: 'inventory',
        name: 'inventory',
        component: () => import('@/modules/inventory/views/InventoryView.vue'),
        meta: { title: '库存系统', icon: 'Box', permission: 'inventory:read' },
      },
      {
        path: 'procurement',
        name: 'procurement',
        component: () => import('@/modules/procurement/views/ProcurementView.vue'),
        meta: {
          title: '采购管理',
          icon: 'Notebook',
          permission: [
            'procurement:rule:manage',
            'procurement:alert:read',
            'procurement:request:create',
            'procurement:request:approve',
            'procurement:order:manage',
            'procurement:order:approve',
            'procurement:receipt:verify',
          ],
        },
      },
      {
        path: 'marketing',
        name: 'marketing',
        component: () => import('@/modules/marketing/views/MarketingView.vue'),
        meta: { title: '营销中心', icon: 'Discount', permission: ['marketing:campaign:manage', 'marketing:coupon:manage'] },
      },

      {
        path: 'finance',
        name: 'finance',
        component: () => import('@/modules/finance/views/FinanceView.vue'),
        meta: { title: '财务中心', icon: 'Coin', permission: 'finance:read' },
      },
      {
        path: 'feedbacks',
        name: 'feedbacks',
        component: () => import('@/modules/feedbacks/views/FeedbackListView.vue'),
        meta: { title: '评价管理', icon: 'ChatDotRound', permission: 'feedback:read' },
      },
      {
        path: 'drones',
        name: 'drones',
        component: () => import('@/modules/drones/views/DroneListView.vue'),
        meta: { title: '无人机中心', icon: 'Promotion', permission: 'drone:read' },
      },
      {
        path: 'drones/monitor',
        name: 'droneMonitor',
        component: () => import('@/modules/drones/views/DroneMonitorView.vue'),
        meta: { title: '全域监控', icon: 'Platform', permission: 'drone:read' },
      },
      {
        path: 'drones/:id',
        name: 'droneDetail',
        component: () => import('@/modules/drones/views/DroneDetailView.vue'),
        meta: { title: '无人机详情', hidden: true, permission: 'drone:read' },
      },
      {
        path: 'alerts',
        name: 'alerts',
        component: () => import('@/modules/alerts/views/AlertListView.vue'),
        meta: { title: '告警中心', icon: 'Warning', permission: 'alert:read' },
      },
      {
        path: 'system/employees',
        name: 'systemEmployees',
        component: () => import('@/modules/system/views/EmployeeManagementView.vue'),
        meta: { title: '员工管理', icon: 'UserFilled', permission: 'system:employee:manage' },
      },
      {
        path: 'system/consumers',
        name: 'systemConsumers',
        component: () => import('@/modules/system/views/ConsumerManagementView.vue'),
        meta: { title: '消费者管理', icon: 'User', permission: 'system:consumer:manage' },
      },
      {
        path: 'system/roles',
        name: 'systemRoles',
        component: () => import('@/modules/system/views/RoleManagementView.vue'),
        meta: { title: '角色权限', icon: 'Key', permission: 'system:rbac:read' },
      },
      {
        path: 'system/departments',
        name: 'systemDepartments',
        component: () => import('@/modules/system/views/DepartmentManagementView.vue'),
        meta: { title: '部门管理', icon: 'Menu', permission: 'system:employee:manage' },
      },
      {
        path: 'system/profile',
        name: 'systemProfile',
        component: () => import('@/modules/system/views/ProfileView.vue'),
        meta: { title: '个人中心', hidden: true },
      },
      {
        path: 'system/settings',
        name: 'systemSettings',
        component: () => import('@/modules/system/views/SystemSettingsView.vue'),
        meta: { title: '系统设置', hidden: true, permission: 'system:rbac:write' },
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

import { createRouter, createWebHashHistory } from 'vue-router'
import AdminLayout from '@/layouts/AdminLayout.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/',
      component: AdminLayout,
      redirect: '/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('@/views/dashboard/index.vue'),
          meta: { title: '数据看板' },
        },
        {
          path: 'trace',
          name: 'trace',
          component: () => import('@/views/trace/index.vue'),
          meta: { title: '溯源查询' },
        },
        {
          path: 'batches',
          name: 'batches',
          component: () => import('@/views/batches/index.vue'),
          meta: { title: '批次管理' },
        },
        {
          path: 'codes',
          name: 'codes',
          component: () => import('@/views/codes/index.vue'),
          meta: { title: '溯源码管理' },
        },
        {
          path: 'entities',
          name: 'entities',
          component: () => import('@/views/entities/index.vue'),
          meta: { title: '主体管理' },
        },
        {
          path: 'certs',
          name: 'certs',
          component: () => import('@/views/certs/index.vue'),
          meta: { title: '凭证管理' },
        },
        {
          path: 'analytics',
          name: 'analytics',
          component: () => import('@/views/analytics/index.vue'),
          meta: { title: '扫码分析' },
        },
        {
          path: 'settings',
          name: 'settings',
          component: () => import('@/views/settings/index.vue'),
          meta: { title: '系统设置' },
        },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/dashboard' },
  ],
  scrollBehavior() {
    return { top: 0 }
  },
})

export default router

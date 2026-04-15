import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/auth' },
    { path: '/auth', component: () => import('@/views/AuthView.vue') },

    // ADMIN
    {
      path: '/admin',
      component: () => import('@/layouts/AdminLayout.vue'),
      meta: { requiresAuth: true, role: 'admin' },
      children: [
        { path: 'dashboard',  component: () => import('@/views/admin/AdminDashboard.vue') },
        { path: 'incidents',  component: () => import('@/views/admin/IncidentsView.vue') },
        { path: 'map',        component: () => import('@/views/admin/MapView.vue') },
        { path: 'zones',      component: () => import('@/views/admin/ZonesView.vue') },
        { path: 'agents',     component: () => import('@/views/admin/AgentsView.vue') },
        { path: 'categories', component: () => import('@/views/admin/CategoriesView.vue') },
        {path: 'resolved',    component: () => import('@/views/admin/ResolvedIncidents.vue'), }] },

    // AGENT
  {
      path: '/agent',
      component: () => import('@/layouts/AgentLayout.vue'),
      meta: { requiresAuth: true, role: 'agent' },
      children: [
        { path: 'done', component: () => import('@/views/agent/DoneView.vue') },
        { path: 'dashboard',    component: () => import('@/views/agent/DashboardView.vue') },
        { path: 'assignments',  component: () => import('@/views/agent/AssignmentsView.vue') },
        { path: 'map',          component: () => import('@/views/agent/MapView.vue') },
      ]
    },

    // CITOYEN
    {
      path: '/citoyen',
      component: () => import('@/layouts/CitoyenLayout.vue'),
      meta: { requiresAuth: true, role: 'citoyen' },
      children: [
        { path: 'dashboard',  component: () => import('@/views/citoyen/DashboardView.vue') },
        { path: 'incidents',  component: () => import('@/views/citoyen/IncidentsView.vue') },
        { path: 'new',        component: () => import('@/views/citoyen/NewIncidentView.vue') },
        { path: 'map',        component: () => import('@/views/citoyen/MapView.vue') },
      ]
    },

    { path: '/:pathMatch(.*)*', redirect: '/auth' }
  ]
})

router.beforeEach((to) => {
  const auth = useAuthStore()

  if (to.meta.requiresAuth && !auth.token) return '/auth'

  if (to.path === '/auth' && auth.token) {
    const role = auth.user?.role
    if (role === 'admin')   return '/admin/dashboard'
    if (role === 'agent')   return '/agent/dashboard'
    if (role === 'citoyen') return '/citoyen/dashboard'
  }

  if (to.meta.role && auth.user?.role !== to.meta.role) {
    const role = auth.user?.role
    if (role === 'admin')   return '/admin/dashboard'
    if (role === 'agent')   return '/agent/dashboard'
    if (role === 'citoyen') return '/citoyen/dashboard'
  }

  return true
})

export default router
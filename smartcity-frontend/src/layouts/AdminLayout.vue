<template>
  <div class="layout">
    <header class="topbar">
      <button class="hamburger" @click="sidebarOpen = !sidebarOpen" aria-label="Menu">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="3" y1="6" x2="21" y2="6"/>
          <line x1="3" y1="12" x2="21" y2="12"/>
          <line x1="3" y1="18" x2="21" y2="18"/>
        </svg>
      </button>
      <span class="topbar-brand">SmartCity</span>
    </header>

    <div v-if="sidebarOpen" class="overlay" @click="sidebarOpen = false" />

    <aside class="sidebar" :class="{ open: sidebarOpen }">
      <div class="sidebar-brand">
        <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
          <circle cx="16" cy="16" r="16" fill="#1a56db"/>
          <path d="M8 20l4-8 4 6 3-4 5 6H8z" fill="white" opacity="0.9"/>
          <circle cx="22" cy="10" r="3" fill="white" opacity="0.7"/>
        </svg>
        <span>SmartCity</span>
      </div>

      <nav class="nav">
        <p class="nav-section">Principal</p>

        <router-link to="/admin/dashboard" class="nav-item" @click="sidebarOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
          Tableau de bord
        </router-link>

        <router-link to="/admin/incidents" class="nav-item" @click="sidebarOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg>
          Incidents
        </router-link>

        <router-link to="/admin/map" class="nav-item" @click="sidebarOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
          Carte
        </router-link>
        <router-link to="/admin/resolved" class="nav-item" @click="sidebarOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 11-5.93-9.14"/>
            <polyline points="22,4 12,14.01 9,11.01"/>
          </svg>
          Incidents résolus
          <span v-if="resolvedCount" class="nav-count nav-count--green">{{ resolvedCount }}</span>
        </router-link>

        <router-link to="/admin/agents" class="nav-item" @click="sidebarOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>
          Gestion des agents
        </router-link>

        <!-- Catégories -->
        <div class="nav-group">
          <button class="nav-item nav-toggle" @click="catsOpen = !catsOpen">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
            Catégories
            <span v-if="adminData.categories.length" class="nav-count">{{ adminData.categories.length }}</span>
            <svg class="chevron" :class="{ open: catsOpen }" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6,9 12,15 18,9"/></svg>
          </button>
          <transition name="submenu">
            <div v-if="catsOpen" class="sub-menu">
              <router-link to="/admin/categories" class="sub-item sub-manage" @click="sidebarOpen = false">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
                Gérer catégories
              </router-link>
              <div v-if="adminData.categories.length === 0" class="sub-empty">Aucune catégorie</div>
              <button
                v-for="cat in adminData.categories"
                :key="cat.id"
                class="sub-item"
                :class="{ active: isActiveFilter('category_id', cat.id) }"
                @click="goToIncidents({ category_id: cat.id })"
              >
                <span class="cat-dot" :style="{ background: cat.color || '#1a56db' }"></span>
                {{ cat.name }}
              </button>
            </div>
          </transition>
        </div>

        <!-- Zones -->
        <div class="nav-group">
          <button class="nav-item nav-toggle" @click="zonesOpen = !zonesOpen">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="3,6 9,3 15,6 21,3 21,18 15,21 9,18 3,21"/></svg>
            Zones
            <span v-if="adminData.zones.length" class="nav-count">{{ adminData.zones.length }}</span>
            <svg class="chevron" :class="{ open: zonesOpen }" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6,9 12,15 18,9"/></svg>
          </button>
          <transition name="submenu">
            <div v-if="zonesOpen" class="sub-menu">
              <router-link to="/admin/zones" class="sub-item sub-manage" @click="sidebarOpen = false">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
                Gérer zones
              </router-link>
              <div v-if="adminData.zones.length === 0" class="sub-empty">Aucune zone</div>
              <button
                v-for="zone in adminData.zones"
                :key="zone.id"
                class="sub-item"
                :class="{ active: isActiveFilter('zone_id', zone.id) }"
                @click="goToIncidents({ zone_id: zone.id })"
              >
                <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/></svg>
                {{ zone.name }}
              </button>
            </div>
          </transition>
        </div>
      </nav>

      <div class="sidebar-footer">
        <div class="user-info">
          <div class="avatar">{{ initials }}</div>
          <div>
            <p class="user-name">{{ auth.user?.name }}</p>
            <p class="user-role">{{ roleLabel }}</p>
          </div>
        </div>
        <button class="logout-btn" @click="handleLogout" title="Déconnexion">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4"/>
            <polyline points="16,17 21,12 16,7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
        </button>
      </div>
    </aside>

    <main class="content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useAdminDataStore } from '@/stores/adminData'
import axios from 'axios'
 
const resolvedCount = ref(0)

const auth = useAuthStore()
const adminData = useAdminDataStore()
const router = useRouter()
const route = useRoute()

const sidebarOpen = ref(false)
const zonesOpen = ref(false)
const catsOpen = ref(false)

const initials = computed(() =>
  auth.user?.name?.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) || 'U'
)
const roleLabel = computed(() =>
  ({ admin: 'Administrateur', agent: 'Agent', citoyen: 'Citoyen' }[auth.user?.role] || auth.user?.role)
)

onMounted(async () => {
  if (auth.user?.role === 'admin' && !adminData.loaded) {
    await adminData.fetchAll()
  }
})

function isActiveFilter(key, id) {
  return route.path === '/admin/incidents' && String(route.query[key]) === String(id)
}

function goToIncidents(query) {
  router.push({ path: '/admin/incidents', query })
  sidebarOpen.value = false
}

async function handleLogout() {
  await auth.logout()
  router.push('/auth')
}
onMounted(async () => {
  if (auth.user?.role === 'admin' && !adminData.loaded) {
    await adminData.fetchAll()
  }
  // Fetch resolved count for badge
  try {
    const res = await axios.get('http://localhost:8000/api/incidents', {
      headers: { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' },
      params: { status: 'RESOLU', per_page: 1 }
    })
    // If your API returns paginated data with a `total` field:
    resolvedCount.value = res.data.total ?? (res.data.data ?? res.data).length
  } catch { /* silent */ }
})
</script>

<style scoped>
.layout { display: flex; min-height: 100vh; }

.sidebar {
  width: 240px;
  background: #0f172a;
  display: flex;
  flex-direction: column;
  padding: 1.5rem 1rem;
  position: fixed;
  top: 0; left: 0;
  height: 100vh;
  overflow-y: auto;
  z-index: 50;
  transition: transform 0.25s ease;
  scrollbar-width: thin;
  scrollbar-color: #1e293b transparent;
}
.sidebar::-webkit-scrollbar { width: 4px; }
.sidebar::-webkit-scrollbar-track { background: transparent; }
.sidebar::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 2px; }

.sidebar-brand { display: flex; align-items: center; gap: 10px; color: white; font-size: 16px; font-weight: 700; margin-bottom: 2rem; padding: 0 0.5rem; flex-shrink: 0; }

.nav { flex: 1; }
.nav-section { color: #475569; font-size: 0.7rem; letter-spacing: 1px; text-transform: uppercase; padding: 0 0.5rem; margin: 1rem 0 0.5rem; }

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  color: #94a3b8;
  cursor: pointer;
  font-size: 0.875rem;
  transition: all 0.15s;
  text-decoration: none;
  margin-bottom: 2px;
  width: 100%;
}
.nav-item:hover { background: rgba(255,255,255,0.06); color: white; }
.nav-item.router-link-active { background: #1e40af; color: white; }

.nav-count {
  margin-left: auto;
  background: #1e293b;
  color: #64748b;
  font-size: 0.65rem;
  padding: 1px 6px;
  border-radius: 10px;
  font-weight: 600;
  margin-right: 2px;
}
.nav-count--green {
  background: #064e3b;
  color: #6ee7b7;
}
.nav-group { margin-bottom: 2px; }

.nav-toggle {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  color: #94a3b8;
  cursor: pointer;
  font-size: 0.875rem;
  transition: all 0.15s;
  background: none;
  border: none;
  text-align: left;
}
.nav-toggle:hover { background: rgba(255,255,255,0.06); color: white; }

.chevron { margin-left: auto; transition: transform 0.2s; flex-shrink: 0; }
.chevron.open { transform: rotate(180deg); }

.sub-menu {
  margin-left: 0.75rem;
  margin-top: 2px;
  margin-bottom: 4px;
  display: flex;
  flex-direction: column;
  gap: 1px;
  border-left: 1px solid #1e293b;
  padding-left: 0.75rem;
  overflow: hidden;
}

.sub-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0.4rem 0.5rem;
  border-radius: 6px;
  color: #64748b;
  font-size: 0.8rem;
  cursor: pointer;
  text-decoration: none;
  background: none;
  border: none;
  text-align: left;
  width: 100%;
  transition: all 0.15s;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.sub-item:hover { background: rgba(255,255,255,0.05); color: #94a3b8; }
.sub-item.active { background: rgba(26,86,219,0.2); color: #60a5fa; }
.sub-manage { color: #475569; border-bottom: 1px solid #1e293b; margin-bottom: 4px; padding-bottom: 6px; border-radius: 0; }
.sub-manage:hover { color: #94a3b8; background: none; }

.sub-empty { font-size: 0.72rem; color: #334155; padding: 0.3rem 0.5rem; font-style: italic; }

.cat-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

/* Submenu transition */
.submenu-enter-active, .submenu-leave-active { transition: opacity 0.15s, transform 0.15s; }
.submenu-enter-from, .submenu-leave-to { opacity: 0; transform: translateY(-4px); }

.sidebar-footer { margin-top: 1.5rem; border-top: 1px solid #1e293b; padding-top: 1rem; display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.user-info { display: flex; align-items: center; gap: 10px; flex: 1; min-width: 0; }
.avatar { width: 32px; height: 32px; background: #1e40af; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 0.72rem; font-weight: 700; flex-shrink: 0; }
.user-name { color: white; font-size: 0.8rem; font-weight: 600; margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.user-role { color: #64748b; font-size: 0.7rem; margin: 0; }
.logout-btn { background: none; border: none; color: #64748b; cursor: pointer; padding: 6px; border-radius: 6px; flex-shrink: 0; }
.logout-btn:hover { color: #ef4444; background: rgba(239,68,68,0.1); }

.content { flex: 1; margin-left: 240px; min-height: 100vh; background: #f1f5f9; overflow-y: auto; }

.topbar {
  display: none;
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 54px;
  background: #0f172a;
  align-items: center;
  gap: 12px;
  padding: 0 1rem;
  z-index: 60;
  border-bottom: 1px solid #1e293b;
}
.topbar-brand { color: white; font-size: 15px; font-weight: 700; }
.hamburger { background: none; border: 1px solid #334155; border-radius: 6px; padding: 5px 7px; cursor: pointer; color: #94a3b8; display: flex; align-items: center; justify-content: center; }

.overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.5); z-index: 45; }

@media (max-width: 1024px) {
  .topbar { display: flex; }
  .sidebar { transform: translateX(-100%); }
  .sidebar.open { transform: translateX(0); }
  .content { margin-left: 0; padding-top: 54px; }
}
</style>
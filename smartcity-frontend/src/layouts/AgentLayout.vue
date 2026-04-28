<template>
  <div class="layout">
    <!-- Mobile top bar -->
    <header class="mobile-topbar">
      <div class="sidebar-brand">
        <svg width="24" height="24" viewBox="0 0 32 32" fill="none">
          <circle cx="16" cy="16" r="16" fill="#0f766e"/>
          <path d="M8 20l4-8 4 6 3-4 5 6H8z" fill="white" opacity="0.9"/>
        </svg>
        <span>SmartCity</span>
      </div>
      <button class="hamburger" @click="mobileOpen = !mobileOpen" :class="{ open: mobileOpen }">
        <span></span><span></span><span></span>
      </button>
    </header>

    <!-- Overlay -->
    <div class="sidebar-overlay" :class="{ visible: mobileOpen }" @click="mobileOpen = false"></div>

    <aside class="sidebar" :class="{ 'mobile-open': mobileOpen }">
      <div class="sidebar-brand desktop-brand">
        <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
          <circle cx="16" cy="16" r="16" fill="#0f766e"/>
          <path d="M8 20l4-8 4 6 3-4 5 6H8z" fill="white" opacity="0.9"/>
        </svg>
        <span>SmartCity</span>
      </div>

      <nav class="nav">
        <router-link to="/agent/dashboard" class="nav-item" @click="mobileOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
          Tableau de bord
        </router-link>
        <router-link to="/agent/assignments" class="nav-item" @click="mobileOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg>
          Mes assignements
        </router-link>
        <router-link to="/agent/map" class="nav-item" @click="mobileOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
          Carte
        </router-link>
        <router-link to="/agent/done" class="nav-item" @click="mobileOpen = false">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 11-5.93-9.14"/>
            <polyline points="22,4 12,14.01 9,11.01"/>
          </svg>
          Terminées
        </router-link>

        <!-- ZONES -->
        <div class="nav-section">
          <button class="nav-section-header" @click="zonesOpen = !zonesOpen">
            <div class="nav-section-left">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/></svg>
              <span>Zones</span>
              <span v-if="adminData.zones.length" class="nav-badge">{{ adminData.zones.length }}</span>
            </div>
            <svg class="chevron" :class="{ open: zonesOpen }" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6,9 12,15 18,9"/></svg>
          </button>
          <div class="nav-sub" :class="{ open: zonesOpen }">
            <div v-if="!adminData.zones.length" class="nav-sub-empty">Aucune zone</div>
            <router-link
              v-for="zone in adminData.zones"
              :key="zone.id"
              :to="{ path: '/agent/assignments', query: { zone_id: zone.id } }"
              class="nav-sub-item"
              @click="mobileOpen = false"
            >
              <span class="sub-dot"></span>
              {{ zone.name }}
            </router-link>
          </div>
        </div>

        <!-- CATEGORIES -->
        <div class="nav-section">
          <button class="nav-section-header" @click="catsOpen = !catsOpen">
            <div class="nav-section-left">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z"/></svg>
              <span>Catégories</span>
              <span v-if="adminData.categories.length" class="nav-badge">{{ adminData.categories.length }}</span>
            </div>
            <svg class="chevron" :class="{ open: catsOpen }" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6,9 12,15 18,9"/></svg>
          </button>
          <div class="nav-sub" :class="{ open: catsOpen }">
            <div v-if="!adminData.categories.length" class="nav-sub-empty">Aucune catégorie</div>
            <router-link
              v-for="cat in adminData.categories"
              :key="cat.id"
              :to="{ path: '/agent/assignments', query: { category_id: cat.id } }"
              class="nav-sub-item"
              @click="mobileOpen = false"
            >
              <span class="sub-dot" :style="{ background: cat.color || '#94a3b8' }"></span>
              {{ cat.name }}
            </router-link>
          </div>
        </div>
      </nav>

      <div class="sidebar-footer">
        <div class="user-info">
          <div class="avatar">{{ initials }}</div>
          <div>
            <p class="user-name">{{ auth.user?.name }}</p>
            <p class="user-role">Agent</p>
          </div>
        </div>
        <button class="logout-btn" @click="handleLogout">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4"/><polyline points="16,17 21,12 16,7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
        </button>
      </div>
    </aside>

    <main class="content"><router-view /></main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useAdminDataStore } from '@/stores/adminData'

const auth = useAuthStore()
const adminData = useAdminDataStore()
const router = useRouter()

const zonesOpen = ref(false)
const catsOpen = ref(false)
const mobileOpen = ref(false)

const initials = computed(() =>
  auth.user?.name?.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) || 'AG'
)

onMounted(async () => {
  if (!adminData.loaded) await adminData.fetchAll()
})

async function handleLogout() {
  await auth.logout()
  router.push('/auth')
}
</script>

<style>
* { box-sizing: border-box; }
.layout { display: flex; min-height: 100vh; font-family: 'Segoe UI', sans-serif; }

/* ── Mobile topbar ── */
.mobile-topbar {
  display: none;
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 56px;
  background: #0f172a;
  align-items: center;
  justify-content: space-between;
  padding: 0 1rem;
  z-index: 200;
}

.hamburger {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  width: 22px;
  height: 16px;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
}
.hamburger span {
  display: block;
  height: 2px;
  background: #94a3b8;
  border-radius: 2px;
  transition: all 0.25s;
  transform-origin: center;
}
.hamburger.open span:nth-child(1) { transform: translateY(7px) rotate(45deg); }
.hamburger.open span:nth-child(2) { opacity: 0; }
.hamburger.open span:nth-child(3) { transform: translateY(-7px) rotate(-45deg); }

/* ── Overlay ── */
.sidebar-overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  z-index: 149;
  opacity: 0;
  transition: opacity 0.25s;
}
.sidebar-overlay.visible { opacity: 1; }

/* ── Sidebar ── */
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
  z-index: 150;
  transition: transform 0.28s cubic-bezier(0.4,0,0.2,1);
}

.desktop-brand { display: flex; }

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  color: white;
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 2rem;
  padding: 0 0.5rem;
}

.nav-item { display: flex; align-items: center; gap: 10px; padding: 0.6rem 0.75rem; border-radius: 8px; color: #94a3b8; text-decoration: none; font-size: 0.875rem; transition: all 0.15s; margin-bottom: 2px; }
.nav-item:hover { background: rgba(255,255,255,0.06); color: white; }
.nav-item.router-link-active { background: #0f766e; color: white; }

.nav-section { margin-top: 6px; }
.nav-section-header {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.55rem 0.75rem;
  border-radius: 8px;
  background: none;
  border: none;
  color: #64748b;
  font-size: 0.78rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  cursor: pointer;
  transition: all 0.15s;
}
.nav-section-header:hover { background: rgba(255,255,255,0.04); color: #94a3b8; }
.nav-section-left { display: flex; align-items: center; gap: 8px; }
.nav-badge { background: #1e293b; color: #64748b; font-size: 0.65rem; font-weight: 700; padding: 1px 6px; border-radius: 10px; }
.chevron { transition: transform 0.2s; color: #475569; flex-shrink: 0; }
.chevron.open { transform: rotate(180deg); }

.nav-sub { overflow: hidden; max-height: 0; transition: max-height 0.25s ease; }
.nav-sub.open { max-height: 400px; }
.nav-sub-item { display: flex; align-items: center; gap: 8px; padding: 0.45rem 0.75rem 0.45rem 1.75rem; border-radius: 6px; color: #64748b; text-decoration: none; font-size: 0.8rem; transition: all 0.15s; margin-bottom: 1px; }
.nav-sub-item:hover { background: rgba(255,255,255,0.05); color: #94a3b8; }
.nav-sub-item.router-link-active { color: #5eead4; background: rgba(15,118,110,0.15); }
.sub-dot { width: 7px; height: 7px; border-radius: 50%; background: #334155; flex-shrink: 0; }
.nav-sub-empty { padding: 0.35rem 0.75rem 0.35rem 1.75rem; font-size: 0.75rem; color: #334155; font-style: italic; }

.sidebar-footer { margin-top: auto; border-top: 1px solid #1e293b; padding-top: 1rem; display: flex; align-items: center; gap: 10px; }
.user-info { display: flex; align-items: center; gap: 10px; flex: 1; }
.avatar { width: 32px; height: 32px; background: #0f766e; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 0.72rem; font-weight: 700; flex-shrink: 0; }
.user-name { color: white; font-size: 0.8rem; font-weight: 600; margin: 0; }
.user-role { color: #64748b; font-size: 0.7rem; margin: 0; }
.logout-btn { background: none; border: none; color: #64748b; cursor: pointer; padding: 6px; border-radius: 6px; flex-shrink: 0; }
.logout-btn:hover { color: #ef4444; }

.content { flex: 1; margin-left: 240px; min-height: 100vh; background: #f1f5f9; }

/* ── Responsive ── */
@media (max-width: 768px) {
  .mobile-topbar { display: flex; }
  .sidebar-overlay { display: block; pointer-events: none; }
  .sidebar-overlay.visible { pointer-events: auto; }

  .desktop-brand { display: none; }

  .sidebar {
    top: 0;
    transform: translateX(-100%);
    padding-top: 1.25rem;
  }
  .sidebar.mobile-open { transform: translateX(0); }

  .content { margin-left: 0; padding-top: 56px; }
}
</style>
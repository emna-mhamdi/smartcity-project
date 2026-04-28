<template>
  <div>
    <!-- Mobile topbar -->
    <header class="topbar" v-if="isMobile">
      <button class="hamburger" @click="sidebarOpen = !sidebarOpen" aria-label="Menu">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="3" y1="6" x2="21" y2="6"/>
          <line x1="3" y1="12" x2="21" y2="12"/>
          <line x1="3" y1="18" x2="21" y2="18"/>
        </svg>
      </button>
      <span class="topbar-brand">SmartCity</span>
      <div class="topbar-avatar">{{ initials }}</div>
    </header>

    <!-- Overlay -->
    <div v-if="sidebarOpen && isMobile" class="overlay" @click="sidebarOpen = false"></div>

    <div class="layout">
      <!-- Sidebar -->
      <aside :class="['sidebar', { open: sidebarOpen }]">
        <div class="sidebar-brand">
          <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
            <circle cx="16" cy="16" r="16" fill="#7c3aed"/>
            <path d="M8 20l4-8 4 6 3-4 5 6H8z" fill="white" opacity="0.9"/>
          </svg>
          <span>SmartCity</span>
          <button v-if="isMobile" class="sidebar-close" @click="sidebarOpen = false" aria-label="Fermer">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <nav class="nav">
          <router-link to="/citoyen/dashboard" class="nav-item" @click="closeSidebarOnMobile">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
            Tableau de bord
          </router-link>
          <router-link to="/citoyen/incidents" class="nav-item" @click="closeSidebarOnMobile">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg>
            Mes signalements
          </router-link>
          <router-link to="/citoyen/map" class="nav-item" @click="closeSidebarOnMobile">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
            Carte
          </router-link>
          <router-link to="/citoyen/new" class="nav-item new-btn" @click="closeSidebarOnMobile">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
            Nouveau signalement
          </router-link>
        </nav>

        <div class="sidebar-footer">
          <div class="user-info">
            <div class="avatar">{{ initials }}</div>
            <div class="user-text">
              <p class="user-name">{{ auth.user?.name }}</p>
              <p class="user-role">Citoyen</p>
            </div>
          </div>
          <button class="logout-btn" @click="handleLogout" title="Déconnexion">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4"/><polyline points="16,17 21,12 16,7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
          </button>
        </div>
      </aside>

      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const sidebarOpen = ref(false)
const isMobile = ref(false)

const initials = computed(() =>
  auth.user?.name?.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) || 'CT'
)

function checkMobile() {
  isMobile.value = window.innerWidth < 1024
  if (!isMobile.value) sidebarOpen.value = false
}

function closeSidebarOnMobile() {
  if (isMobile.value) sidebarOpen.value = false
}

async function handleLogout() {
  await auth.logout()
  router.push('/auth')
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style scoped>
.layout {
  display: flex;
  min-height: 100vh;
  font-family: 'Segoe UI', sans-serif;
}

/* ── Sidebar ── */
.sidebar {
  width: 240px;
  background: #0f172a;
  display: flex;
  flex-direction: column;
  padding: 1.5rem 1rem;
  position: fixed;
  top: 0;
  left: 0;
  height: 100vh;
  overflow-y: auto;
  z-index: 50;
  transition: transform 0.25s ease;
}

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

.sidebar-close {
  margin-left: auto;
  background: none;
  border: none;
  color: #94a3b8;
  cursor: pointer;
  padding: 4px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.sidebar-close:hover { color: white; }

.nav { display: flex; flex-direction: column; }

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  color: #94a3b8;
  text-decoration: none;
  font-size: 0.875rem;
  transition: all 0.15s;
  margin-bottom: 2px;
}
.nav-item:hover { background: rgba(255,255,255,0.06); color: white; }
.nav-item.router-link-active { background: #7c3aed; color: white; }
.new-btn { margin-top: 0.5rem; border: 1px dashed #475569; }

.sidebar-footer {
  margin-top: auto;
  border-top: 1px solid #1e293b;
  padding-top: 1rem;
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-info { display: flex; align-items: center; gap: 10px; flex: 1; min-width: 0; }
.user-text { min-width: 0; flex: 1; }

.avatar {
  width: 32px;
  height: 32px;
  background: #7c3aed;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 0.72rem;
  font-weight: 700;
  flex-shrink: 0;
}
.user-name { color: white; font-size: 0.8rem; font-weight: 600; margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.user-role { color: #64748b; font-size: 0.7rem; margin: 0; }

.logout-btn {
  background: none;
  border: none;
  color: #64748b;
  cursor: pointer;
  padding: 6px;
  border-radius: 6px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
}
.logout-btn:hover { color: #ef4444; }

/* ── Main content ── */
.content {
  flex: 1;
  margin-left: 240px;
  min-height: 100vh;
  background: #f1f5f9;
}

/* ── Mobile topbar ── */
.topbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 54px;
  background: #0f172a;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 1rem;
  z-index: 60;
  border-bottom: 1px solid #1e293b;
}
.topbar-brand { color: white; font-size: 15px; font-weight: 700; flex: 1; }
.topbar-avatar {
  width: 30px;
  height: 30px;
  background: #7c3aed;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 0.68rem;
  font-weight: 700;
}
.hamburger {
  background: none;
  border: 1px solid #334155;
  border-radius: 6px;
  padding: 5px 7px;
  cursor: pointer;
  color: #94a3b8;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ── Overlay ── */
.overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 40;
}

/* ── Responsive ── */
@media (max-width: 1023px) {
  .sidebar {
    transform: translateX(-100%);
    width: 260px;
    top: 0;
    z-index: 55;
  }
  .sidebar.open {
    transform: translateX(0);
    box-shadow: 4px 0 24px rgba(0,0,0,0.3);
  }
  .content {
    margin-left: 0;
    padding-top: 54px;
  }
}
</style>
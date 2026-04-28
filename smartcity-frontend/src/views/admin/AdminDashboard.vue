<template>
  <div class="dashboard-page">

    <header class="topbar">
      <div>
        <h1>Tableau de bord</h1>
        <p class="topbar-sub">{{ today }}</p>
      </div>
      <button class="btn-outline" @click="refreshAll">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23,4 23,10 17,10"/><path d="M20.49 15a9 9 0 11-2.12-9.36L23 10"/></svg>
        Actualiser
      </button>
    </header>

    <div class="page-content">
      <div v-if="loading" class="loading-state">Chargement des données...</div>

      <template v-else>
        <!-- Stats -->
        <div class="stats-grid">
          <div v-for="stat in stats" :key="stat.label" class="stat-card" :style="{ borderTop: `3px solid ${stat.color}` }">
            <div class="stat-header">
              <span class="stat-label">{{ stat.label }}</span>
              <span class="stat-icon" :style="{ background: stat.color + '18', color: stat.color }" v-html="stat.icon"></span>
            </div>
            <p class="stat-value">{{ stat.value }}</p>
            <p class="stat-trend" :class="stat.trend > 0 ? 'up' : 'down'">
              {{ stat.trend > 0 ? '↑' : '↓' }} {{ Math.abs(stat.trend) }}% ce mois
            </p>
          </div>
        </div>

        <!-- Content grid -->
        <div class="content-grid">
          <!-- Incidents table -->
          <div class="card table-card">
            <div class="card-header">
              <h3>Incidents récents</h3>
              <select v-model="filterStatus" class="select-sm">
                <option value="">Tous les statuts</option>
                <option value="EN_ATTENTE">En attente</option>
                <option value="VALIDE">Validé</option>
                <option value="EN_COURS">En cours</option>
                <option value="RESOLU">Résolu</option>
                <option value="REJETE">Rejeté</option>
              </select>
            </div>
            <div v-if="filteredIncidents.length === 0" class="empty-table">Aucun incident trouvé.</div>
            <div v-else class="table-wrap">
              <table class="table">
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Titre</th>
                    <th class="hide-sm">Catégorie</th>
                    <th class="hide-md">Signalé par</th>
                    <th>Statut</th>
                    <th class="hide-sm">Date</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="inc in filteredIncidents.slice(0, 8)" :key="inc.id"
                      @click="openDetail(inc)" style="cursor:pointer">
                    <td class="id-cell">#{{ inc.id }}</td>
                    <td class="title-cell">{{ inc.title }}</td>
                    <td class="hide-sm"><span class="tag">{{ inc.category?.name || '—' }}</span></td>
                    <td class="hide-md muted">{{ inc.user?.name || '—' }}</td>
                    <td><span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span></td>
                    <td class="hide-sm date-cell">{{ formatDate(inc.created_at) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Right column -->
          <div class="right-col">
            <!-- Donut -->
            <div class="card">
              <div class="card-header"><h3>Répartition statuts</h3></div>
              <div class="donut-wrap">
                <svg width="110" height="110" viewBox="0 0 120 120">
                  <circle cx="60" cy="60" r="45" fill="none" stroke="#e2e8f0" stroke-width="18"/>
                  <circle cx="60" cy="60" r="45" fill="none" stroke="#f59e0b" stroke-width="18"
                    :stroke-dasharray="`${totalIncidents > 0 ? (statusDist.EN_ATTENTE / totalIncidents) * 282.7 : 0} 282.7`"
                    stroke-dashoffset="0" stroke-linecap="round" transform="rotate(-90 60 60)"/>
                  <circle cx="60" cy="60" r="45" fill="none" stroke="#3b82f6" stroke-width="18"
                    :stroke-dasharray="`${totalIncidents > 0 ? (statusDist.EN_COURS / totalIncidents) * 282.7 : 0} 282.7`"
                    :stroke-dashoffset="`${totalIncidents > 0 ? -(statusDist.EN_ATTENTE / totalIncidents) * 282.7 : 0}`"
                    stroke-linecap="round" transform="rotate(-90 60 60)"/>
                  <circle cx="60" cy="60" r="45" fill="none" stroke="#10b981" stroke-width="18"
                    :stroke-dasharray="`${totalIncidents > 0 ? (statusDist.RESOLU / totalIncidents) * 282.7 : 0} 282.7`"
                    :stroke-dashoffset="`${totalIncidents > 0 ? -((statusDist.EN_ATTENTE + statusDist.EN_COURS) / totalIncidents) * 282.7 : 0}`"
                    stroke-linecap="round" transform="rotate(-90 60 60)"/>
                  <text x="60" y="56" text-anchor="middle" font-size="14" font-weight="700" fill="#0f172a">{{ totalIncidents }}</text>
                  <text x="60" y="70" text-anchor="middle" font-size="9" fill="#94a3b8">total</text>
                </svg>
                <div class="legend">
                  <div v-for="l in legendItems" :key="l.label" class="legend-item">
                    <span class="legend-dot" :style="{ background: l.color }"></span>
                    <span class="legend-label">{{ l.label }}</span>
                    <span class="legend-val">{{ l.val }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Agents actifs -->
            <div class="card">
              <div class="card-header">
                <h3>Agents actifs</h3>
                <!-- Spinner shown while refreshing agents only -->
                <svg v-if="agentsRefreshing" class="spin-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2">
                  <polyline points="23,4 23,10 17,10"/><path d="M20.49 15a9 9 0 11-2.12-9.36L23 10"/>
                </svg>
              </div>
              <div v-if="agents.length === 0" class="empty-table">Aucun agent.</div>
              <div v-else class="agents-list">
                <div v-for="agent in agents.slice(0, 5)" :key="agent.id" class="agent-row">
                  <div class="agent-avatar">{{ agentInitials(agent.name) }}</div>
                  <div class="agent-info">
                    <p class="agent-name">{{ agent.name }}</p>
                    <div class="progress-bar">
                      <div class="progress-fill" :style="{ width: agentPct(agent) + '%' }"></div>
                    </div>
                  </div>
                  <!-- assignments_count is now returned by the API -->
                  <span class="agent-count">{{ agent.assignments_count ?? 0 }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Modal Détail -->
    <div v-if="showDetailModal" class="modal-overlay" @click.self="showDetailModal = false">
      <div class="modal modal-detail">
        <div class="modal-header">
          <h3>Incident #{{ detailIncident?.id }}</h3>
          <button class="close-btn" @click="showDetailModal = false">✕</button>
        </div>
        <div class="modal-body">
          <img v-if="detailIncident?.image_url" :src="detailIncident.image_url" class="detail-image" alt="photo" />
          <div class="detail-grid">
            <div class="detail-row">
              <span class="detail-label">Titre</span>
              <span class="detail-value">{{ detailIncident?.title }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Description</span>
              <span class="detail-value">{{ detailIncident?.description }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Statut</span>
              <span :class="['badge', detailIncident?.status]">{{ statusLabel(detailIncident?.status) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Catégorie</span>
              <span class="detail-value">{{ detailIncident?.category?.name }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Signalé par</span>
              <span class="detail-value">{{ detailIncident?.user?.name || '—' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Adresse</span>
              <span class="detail-value">{{ detailIncident?.address || '—' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Date</span>
              <span class="detail-value">{{ formatDate(detailIncident?.created_at) }}</span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showDetailModal = false">Fermer</button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const incidents = ref([])
const agents = ref([])
const loading = ref(true)
const agentsRefreshing = ref(false)
const filterStatus = ref('')

const showDetailModal = ref(false)
const detailIncident = ref(null)

const today = new Date().toLocaleDateString('fr-FR', {
  weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
})

const API = 'http://localhost:8000/api'
const headers = computed(() => ({ Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }))

// ─── Fetch agents with fresh assignments_count ────────────────────────────────
async function fetchAgents() {
  agentsRefreshing.value = true
  try {
    const res = await axios.get(`${API}/users`, { headers: headers.value })
    const allUsers = res.data.data || res.data
    // assignments_count is now included by withCount('assignments') in UserController
    agents.value = allUsers
      .filter(u => u.role === 'agent')
      .sort((a, b) => (b.assignments_count ?? 0) - (a.assignments_count ?? 0))
  } catch (e) {
    console.error('fetchAgents error:', e)
  } finally {
    agentsRefreshing.value = false
  }
}

// ─── Fetch incidents ──────────────────────────────────────────────────────────
async function fetchIncidents() {
  try {
    const res = await axios.get(`${API}/incidents`, { headers: headers.value })
    incidents.value = res.data.data || res.data
  } catch (e) {
    console.error('fetchIncidents error:', e)
  }
}

// ─── Refresh everything (button + polling) ────────────────────────────────────
async function refreshAll() {
  await Promise.all([fetchIncidents(), fetchAgents()])
}

// ─── Poll every 30 s so the dashboard stays live without manual refresh ───────
let pollTimer = null

onMounted(async () => {
  try {
    await refreshAll()
  } finally {
    loading.value = false
  }
  pollTimer = setInterval(fetchAgents, 30_000) // refresh agent counts every 30 s
})

onUnmounted(() => clearInterval(pollTimer))

// ─── Detail modal ─────────────────────────────────────────────────────────────
function openDetail(inc) {
  detailIncident.value = inc
  showDetailModal.value = true
}

// ─── Stats cards ──────────────────────────────────────────────────────────────
const stats = computed(() => [
  {
    label: 'Total incidents',
    value: incidents.value.length.toLocaleString(),
    trend: 12, color: '#1a56db',
    icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg>'
  },
  {
    label: 'En attente',
    value: incidents.value.filter(i => i.status === 'EN_ATTENTE').length,
    trend: -8, color: '#f59e0b',
    icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12,6 12,12 16,14"/></svg>'
  },
  {
    label: 'En cours',
    value: incidents.value.filter(i => i.status === 'EN_COURS').length,
    trend: 5, color: '#3b82f6',
    icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23,4 23,10 17,10"/><path d="M20.49 15a9 9 0 11-2.12-9.36L23 10"/></svg>'
  },
  {
    label: 'Résolus',
    value: incidents.value.filter(i => i.status === 'RESOLU').length,
    trend: 18, color: '#10b981',
    icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20,6 9,17 4,12"/></svg>'
  },
])

// ─── Donut chart ──────────────────────────────────────────────────────────────
const statusDist = computed(() => ({
  EN_ATTENTE: incidents.value.filter(i => i.status === 'EN_ATTENTE').length,
  EN_COURS:   incidents.value.filter(i => i.status === 'EN_COURS').length,
  RESOLU:     incidents.value.filter(i => i.status === 'RESOLU').length,
  REJETE:     incidents.value.filter(i => i.status === 'REJETE').length,
}))

const totalIncidents = computed(() => incidents.value.length)

const legendItems = computed(() => [
  { label: 'En attente', color: '#f59e0b', val: statusDist.value.EN_ATTENTE },
  { label: 'En cours',   color: '#3b82f6', val: statusDist.value.EN_COURS },
  { label: 'Résolu',     color: '#10b981', val: statusDist.value.RESOLU },
  { label: 'Rejeté',     color: '#ef4444', val: statusDist.value.REJETE },
])

const filteredIncidents = computed(() =>
  filterStatus.value
    ? incidents.value.filter(i => i.status === filterStatus.value)
    : incidents.value
)

// ─── Agent helpers ────────────────────────────────────────────────────────────
function agentInitials(name) {
  return name?.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) || 'AG'
}

function agentPct(agent) {
  const max = Math.max(...agents.value.map(a => a.assignments_count ?? 0), 1)
  return Math.round(((agent.assignments_count ?? 0) / max) * 100)
}

function statusLabel(s) {
  const map = { EN_ATTENTE: 'En attente', EN_COURS: 'En cours', RESOLU: 'Résolu', REJETE: 'Rejeté', VALIDE: 'Validé' }
  return map[s] || s
}

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('fr-FR') : '—'
}
</script>

<style scoped>
.dashboard-page {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: #f1f5f9;
  font-family: 'DM Sans', system-ui, sans-serif;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.25rem 1.5rem;
  background: white;
  border-bottom: 1px solid #e2e8f0;
  position: sticky;
  top: 0;
  z-index: 10;
}
.topbar h1 { font-size: 1.2rem; font-weight: 700; color: #0f172a; margin: 0; }
.topbar-sub { color: #94a3b8; font-size: 0.78rem; margin-top: 2px; text-transform: capitalize; }

.btn-outline {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0.45rem 0.875rem;
  background: white;
  border: 1.5px solid #e2e8f0;
  border-radius: 8px;
  font-size: 0.82rem;
  cursor: pointer;
  color: #374151;
  white-space: nowrap;
  flex-shrink: 0;
}
.btn-outline:hover { border-color: #1a56db; color: #1a56db; }

.spin-icon {
  animation: spin 1s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.page-content { padding: 1.25rem 1.5rem; flex: 1; }
.loading-state { padding: 3rem; text-align: center; color: #94a3b8; }

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 1.25rem;
}
.stat-card { background: white; border-radius: 12px; padding: 1.1rem; border: 1px solid #e2e8f0; }
.stat-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.6rem; }
.stat-label { font-size: 0.75rem; color: #94a3b8; font-weight: 500; }
.stat-icon { width: 32px; height: 32px; border-radius: 8px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.stat-value { font-size: 1.5rem; font-weight: 700; color: #0f172a; margin: 0; letter-spacing: -0.5px; }
.stat-trend { font-size: 0.72rem; margin-top: 3px; }
.stat-trend.up { color: #10b981; }
.stat-trend.down { color: #ef4444; }

.content-grid {
  display: grid;
  grid-template-columns: 1fr 290px;
  gap: 12px;
  align-items: start;
}

.card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.875rem 1.1rem;
  border-bottom: 1px solid #e2e8f0;
}
.card-header h3 { font-size: 0.875rem; font-weight: 700; color: #0f172a; margin: 0; }
.select-sm { padding: 0.3rem 0.6rem; border: 1px solid #e2e8f0; border-radius: 6px; font-size: 0.75rem; color: #374151; background: white; outline: none; }

.empty-table { padding: 1.5rem; text-align: center; color: #94a3b8; font-size: 0.85rem; }

.table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
.table th { padding: 0.65rem 1rem; text-align: left; font-size: 0.68rem; color: #94a3b8; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; background: #f8fafc; white-space: nowrap; }
.table td { padding: 0.65rem 1rem; border-top: 1px solid #f1f5f9; color: #374151; }
.table tr:hover td { background: #f8fafc; }
.id-cell { color: #94a3b8; font-size: 0.72rem; white-space: nowrap; }
.title-cell { font-weight: 500; color: #0f172a; max-width: 160px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.date-cell { color: #94a3b8; white-space: nowrap; }
.muted { color: #64748b; }

.tag { background: #f1f5f9; color: #475569; padding: 2px 7px; border-radius: 4px; font-size: 0.7rem; white-space: nowrap; }
.badge { padding: 2px 8px; border-radius: 20px; font-size: 0.7rem; font-weight: 600; white-space: nowrap; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }

.right-col { display: flex; flex-direction: column; gap: 12px; }

.donut-wrap { display: flex; align-items: center; gap: 0.875rem; padding: 0.875rem 1.1rem; }
.legend { display: flex; flex-direction: column; gap: 7px; flex: 1; min-width: 0; }
.legend-item { display: flex; align-items: center; gap: 7px; font-size: 0.75rem; }
.legend-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.legend-label { color: #64748b; flex: 1; }
.legend-val { color: #0f172a; font-weight: 600; }

.agents-list { padding: 0.75rem 1.1rem 1rem; display: flex; flex-direction: column; gap: 10px; }
.agent-row { display: flex; align-items: center; gap: 8px; }
.agent-avatar { width: 28px; height: 28px; background: #eff6ff; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #1a56db; font-size: 0.62rem; font-weight: 700; flex-shrink: 0; }
.agent-info { flex: 1; min-width: 0; }
.agent-name { font-size: 0.78rem; font-weight: 500; color: #0f172a; margin: 0 0 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.progress-bar { height: 4px; background: #f1f5f9; border-radius: 2px; }
.progress-fill { height: 100%; background: #1a56db; border-radius: 2px; transition: width 0.3s; }
.agent-count { font-size: 0.75rem; font-weight: 700; color: #0f172a; }

.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 480px; max-width: 100%; display: flex; flex-direction: column; }
.modal-detail { width: 560px; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }

.detail-image { width: 100%; max-height: 220px; object-fit: cover; border-radius: 10px; margin-bottom: 0.5rem; }
.detail-grid { display: flex; flex-direction: column; }
.detail-row { display: flex; justify-content: space-between; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid #f1f5f9; gap: 12px; }
.detail-row:last-child { border-bottom: none; }
.detail-label { font-size: 0.72rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; min-width: 90px; padding-top: 2px; }
.detail-value { font-size: 0.85rem; color: #0f172a; text-align: right; }

@media (max-width: 1100px) {
  .content-grid { grid-template-columns: 1fr; }
  .right-col { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
}
@media (max-width: 900px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .hide-md { display: none; }
}
@media (max-width: 768px) {
  .topbar { padding: 0.875rem 1rem; }
  .topbar h1 { font-size: 1rem; }
  .topbar-sub { display: none; }
  .page-content { padding: 1rem; }
  .right-col { grid-template-columns: 1fr !important; }
  .hide-sm { display: none; }
}
@media (max-width: 480px) {
  .stats-grid { grid-template-columns: 1fr 1fr; gap: 8px; }
  .stat-value { font-size: 1.25rem; }
  .donut-wrap { flex-direction: column; align-items: center; text-align: center; }
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; max-height: 90vh; }
  .modal-body { overflow-y: auto; }
}
</style>
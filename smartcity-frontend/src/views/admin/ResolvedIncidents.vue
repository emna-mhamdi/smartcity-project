<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>
          <span class="title-icon">✓</span>
          Incidents résolus
        </h1>
        <p class="page-sub">{{ filteredIncidents.length }} incident(s) résolu(s)</p>
      </div>
      <div class="header-stats">
        <div class="stat-pill">
          <span class="stat-dot"></span>
          <span class="stat-text">Aujourd'hui : {{ todayCount }}</span>
        </div>
        <div class="stat-pill stat-pill--week">
          <span class="stat-text">Cette semaine : {{ weekCount }}</span>
        </div>
      </div>
    </div>

    <!-- Active filter chips -->
    <div v-if="hasActiveFilters" class="chips-bar">
      <span class="chip-label">Filtres actifs :</span>
      <button v-if="filterCategory" class="chip" @click="filterCategory = ''">
        <span class="chip-dot" :style="{ background: activeCategoryColor }"></span>
        {{ activeCategoryName }}
        <span class="chip-x">✕</span>
      </button>
      <button v-if="filterZone" class="chip" @click="filterZone = ''">
        <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/></svg>
        {{ activeZoneName }}
        <span class="chip-x">✕</span>
      </button>
      <button v-if="filterAgent" class="chip" @click="filterAgent = ''">
        <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
        {{ activeAgentName }}
        <span class="chip-x">✕</span>
      </button>
      <button class="chip chip-clear" @click="clearFilters">Tout effacer</button>
    </div>

    <div class="filters-bar">
      <div class="search-wrap">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        <input v-model="search" type="text" placeholder="Rechercher..." class="search-input" />
        <button v-if="search" class="search-clear" @click="search = ''">✕</button>
      </div>
      <div class="filter-row">
        <select v-model="filterCategory" class="filter-select">
          <option value="">Toutes les catégories</option>
          <option v-for="cat in adminData.categories" :key="cat.id" :value="String(cat.id)">{{ cat.name }}</option>
        </select>
        <select v-model="filterZone" class="filter-select">
          <option value="">Toutes les zones</option>
          <option v-for="zone in adminData.zones" :key="zone.id" :value="String(zone.id)">{{ zone.name }}</option>
        </select>
        <select v-model="filterAgent" class="filter-select">
          <option value="">Tous les agents</option>
          <option v-for="agent in agents" :key="agent.id" :value="String(agent.id)">{{ agent.name }}</option>
        </select>
        <select v-model="sortBy" class="filter-select">
          <option value="resolved_desc">Résolu : plus récent</option>
          <option value="resolved_asc">Résolu : plus ancien</option>
          <option value="title_asc">Titre A→Z</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="empty-state">
      <div class="spinner"></div>
      <p>Chargement...</p>
    </div>

    <div v-else-if="filteredIncidents.length === 0" class="empty-state">
      <div class="empty-icon">
        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#cbd5e1" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><path d="M8 12l3 3 5-5"/></svg>
      </div>
      <p>Aucun incident résolu trouvé.</p>
      <button v-if="hasActiveFilters" class="btn-link" @click="clearFilters">Effacer les filtres</button>
    </div>

    <!-- Desktop Table -->
    <div v-else class="table-container desktop-only">
      <div class="table-scroll">
        <table class="table">
          <thead>
            <tr>
              <th>Titre</th>
              <th class="col-category">Catégorie</th>
              <th class="col-zone">Zone</th>
              <th class="col-user">Signalé par</th>
              <th class="col-agent">Agent</th>
              <th class="col-date">Signalé le</th>
              <th class="col-date">Résolu le</th>
              <th class="col-duration">Durée</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="inc in filteredIncidents"
              :key="inc.id"
              @click="openDetail(inc)"
              style="cursor:pointer"
              :class="{ 'row-new': isNew(inc) }"
            >
              <td>
                <div class="inc-title-wrap">
                  <span v-if="isNew(inc)" class="new-badge">Nouveau</span>
                  <p class="inc-title">{{ inc.title }}</p>
                </div>
                <p class="inc-desc">{{ inc.description }}</p>
              </td>
              <td class="col-category">
                <span class="tag" v-if="inc.category">
                  <span class="tag-dot" :style="{ background: inc.category.color || '#94a3b8' }"></span>
                  {{ inc.category.name }}
                </span>
                <span v-else class="muted">—</span>
              </td>
              <td class="col-zone muted">{{ inc.zone?.name || '—' }}</td>
              <td class="col-user muted">{{ inc.user?.name || '—' }}</td>
              <td class="col-agent">
                <span v-if="agentName(inc)" class="agent-tag">
                  <span class="agent-avatar">{{ agentInitials(inc) }}</span>
                  {{ agentName(inc) }}
                </span>
                <span v-else class="muted">—</span>
              </td>
              <td class="col-date muted">{{ formatDate(inc.reported_at || inc.created_at) }}</td>
              <td class="col-date"><span class="resolved-date">{{ formatDate(inc.resolved_at) }}</span></td>
              <td class="col-duration">
                <span class="duration-pill" :class="durationClass(inc)">{{ resolutionDuration(inc) }}</span>
              </td>
              <td>
                <div class="action-btns" @click.stop>
                  <button class="btn-detail" @click="openDetail(inc)">Détail</button>
                  <button class="btn-reopen" @click="reopenIncident(inc)">↩ Rouvrir</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="summary-bar">
        <span class="muted" style="font-size:0.78rem">
          Durée moyenne : <strong>{{ avgDuration }}</strong>
        </span>
        <span class="muted" style="font-size:0.78rem">
          Total affiché : <strong>{{ filteredIncidents.length }}</strong>
        </span>
      </div>
    </div>

    <!-- Mobile Cards -->
    <div v-if="!loading && filteredIncidents.length > 0" class="cards-mobile mobile-only">
      <div v-for="inc in filteredIncidents" :key="inc.id" class="res-card" :class="{ 'card-new': isNew(inc) }" @click="openDetail(inc)">
        <div class="res-card-header">
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
            <span v-if="isNew(inc)" class="new-badge">Nouveau</span>
            <span class="resolved-date" style="font-size:0.75rem">Résolu : {{ formatDate(inc.resolved_at) }}</span>
            <span class="duration-pill" :class="durationClass(inc)" style="font-size:0.68rem">{{ resolutionDuration(inc) }}</span>
          </div>
        </div>
        <p class="inc-title" style="margin:6px 0 2px">{{ inc.title }}</p>
        <p class="inc-desc" style="margin:0 0 10px">{{ inc.description }}</p>
        <div class="res-card-meta">
          <span v-if="inc.category" class="tag">
            <span class="tag-dot" :style="{ background: inc.category.color || '#94a3b8' }"></span>
            {{ inc.category.name }}
          </span>
          <span v-if="inc.zone" class="muted" style="font-size:0.75rem">{{ inc.zone.name }}</span>
          <span v-if="agentName(inc)" class="agent-tag" style="font-size:0.75rem">
            <span class="agent-avatar" style="width:18px;height:18px;font-size:0.55rem">{{ agentInitials(inc) }}</span>
            {{ agentName(inc) }}
          </span>
        </div>
        <div class="res-card-actions" @click.stop>
          <button class="btn-detail" @click="openDetail(inc)">Détail</button>
          <button class="btn-reopen" @click="reopenIncident(inc)">↩ Rouvrir</button>
        </div>
      </div>

      <div class="summary-bar" style="border-radius:12px;margin-top:4px">
        <span class="muted" style="font-size:0.78rem">Durée moyenne : <strong>{{ avgDuration }}</strong></span>
        <span class="muted" style="font-size:0.78rem">Total : <strong>{{ filteredIncidents.length }}</strong></span>
      </div>
    </div>

    <!-- Detail Modal -->
    <div v-if="showDetailModal" class="modal-overlay" @click.self="showDetailModal = false">
      <div class="modal modal-detail">
        <div class="modal-header">
          <div style="display:flex;align-items:center;gap:10px">
            <span class="badge RESOLU" style="font-size:0.7rem">Résolu</span>
            <h3>Détail de l'incident</h3>
          </div>
          <button class="close-btn" @click="showDetailModal = false">✕</button>
        </div>
        <div class="modal-body">
          <img v-if="detailIncident?.image_url" :src="detailIncident.image_url" class="detail-image" alt="photo" />
          <div class="detail-grid">
            <div class="detail-row"><span class="detail-label">Titre</span><span class="detail-value">{{ detailIncident?.title }}</span></div>
            <div class="detail-row"><span class="detail-label">Description</span><span class="detail-value">{{ detailIncident?.description }}</span></div>
            <div class="detail-row"><span class="detail-label">Catégorie</span>
              <span class="detail-value">
                <span class="tag" v-if="detailIncident?.category">
                  <span class="tag-dot" :style="{ background: detailIncident.category.color || '#94a3b8' }"></span>
                  {{ detailIncident.category.name }}
                </span>
                <span v-else>—</span>
              </span>
            </div>
            <div class="detail-row"><span class="detail-label">Zone</span><span class="detail-value">{{ detailIncident?.zone?.name || '—' }}</span></div>
            <div class="detail-row"><span class="detail-label">Signalé par</span><span class="detail-value">{{ detailIncident?.user?.name || '—' }}</span></div>
            <div class="detail-row"><span class="detail-label">Agent</span><span class="detail-value">{{ agentName(detailIncident) || '—' }}</span></div>
            <div class="detail-row"><span class="detail-label">Adresse</span><span class="detail-value">{{ detailIncident?.address || '—' }}</span></div>
            <div class="detail-row"><span class="detail-label">Signalé le</span><span class="detail-value">{{ formatDate(detailIncident?.reported_at || detailIncident?.created_at) }}</span></div>
            <div class="detail-row"><span class="detail-label">Résolu le</span><span class="detail-value resolved-date">{{ formatDate(detailIncident?.resolved_at) }}</span></div>
            <div class="detail-row"><span class="detail-label">Durée</span>
              <span class="detail-value"><span class="duration-pill" :class="durationClass(detailIncident)">{{ resolutionDuration(detailIncident) }}</span></span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-reopen" @click="reopenIncident(detailIncident); showDetailModal = false">↩ Rouvrir</button>
          <button class="btn-cancel" @click="showDetailModal = false">Fermer</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import { useAdminDataStore } from '@/stores/adminData'

const auth = useAuthStore()
const adminData = useAdminDataStore()

const incidents = ref([])
const agents = ref([])
const loading = ref(true)
const search = ref('')
const filterCategory = ref('')
const filterZone = ref('')
const filterAgent = ref('')
const sortBy = ref('resolved_desc')
const showDetailModal = ref(false)
const detailIncident = ref(null)

const API = 'http://localhost:8000/api'
const headers = () => ({ Authorization: `Bearer ${auth.token}`, Accept: 'application/json' })

onMounted(async () => {
  if (!adminData.loaded) await adminData.fetchAll()
  try {
    const [incRes, userRes] = await Promise.all([
      axios.get(`${API}/incidents`, { headers: headers(), params: { status: 'RESOLU', per_page: 200 } }),
      axios.get(`${API}/users`, { headers: headers() }),
    ])
    const raw = incRes.data.data || incRes.data
    incidents.value = raw.filter(i => i.status === 'RESOLU')
    agents.value = (userRes.data.data || userRes.data).filter(u => u.role === 'agent')
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

function agentForIncident(inc) {
  if (!inc) return null
  return agents.value.find(a => a.id === inc.assigned_agent_id) || null
}
function agentName(inc) { return agentForIncident(inc)?.name || '' }
function agentInitials(inc) {
  const name = agentName(inc)
  return name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2)
}

const hasActiveFilters = computed(() =>
  !!filterCategory.value || !!filterZone.value || !!filterAgent.value || !!search.value
)
const activeCategoryName = computed(() =>
  adminData.categories.find(c => String(c.id) === filterCategory.value)?.name || ''
)
const activeCategoryColor = computed(() =>
  adminData.categories.find(c => String(c.id) === filterCategory.value)?.color || '#94a3b8'
)
const activeZoneName = computed(() =>
  adminData.zones.find(z => String(z.id) === filterZone.value)?.name || ''
)
const activeAgentName = computed(() =>
  agents.value.find(a => String(a.id) === filterAgent.value)?.name || ''
)

function clearFilters() {
  search.value = ''
  filterCategory.value = ''
  filterZone.value = ''
  filterAgent.value = ''
}

const filteredIncidents = computed(() => {
  let list = incidents.value.filter(i => {
    const q = search.value.toLowerCase()
    const matchSearch = !q || i.title?.toLowerCase().includes(q) || i.category?.name?.toLowerCase().includes(q) || i.zone?.name?.toLowerCase().includes(q) || i.description?.toLowerCase().includes(q)
    const matchCat   = !filterCategory.value || String(i.category_id) === filterCategory.value
    const matchZone  = !filterZone.value     || String(i.zone_id)     === filterZone.value
    const matchAgent = !filterAgent.value    || String(i.assigned_agent_id) === filterAgent.value
    return matchSearch && matchCat && matchZone && matchAgent
  })
  list = [...list].sort((a, b) => {
    if (sortBy.value === 'resolved_asc') return new Date(a.resolved_at) - new Date(b.resolved_at)
    if (sortBy.value === 'title_asc')    return (a.title || '').localeCompare(b.title || '')
    return new Date(b.resolved_at) - new Date(a.resolved_at)
  })
  return list
})

const todayCount = computed(() => {
  const today = new Date().toDateString()
  return incidents.value.filter(i => i.resolved_at && new Date(i.resolved_at).toDateString() === today).length
})
const weekCount = computed(() => {
  const weekAgo = new Date(); weekAgo.setDate(weekAgo.getDate() - 7)
  return incidents.value.filter(i => i.resolved_at && new Date(i.resolved_at) >= weekAgo).length
})

function resolutionDuration(inc) {
  if (!inc?.resolved_at) return '—'
  const start = new Date(inc.reported_at || inc.created_at)
  const end   = new Date(inc.resolved_at)
  const diffMs = end - start
  if (diffMs < 0) return '—'
  const mins  = Math.floor(diffMs / 60000)
  const hours = Math.floor(mins / 60)
  const days  = Math.floor(hours / 24)
  if (days > 0)  return `${days}j ${hours % 24}h`
  if (hours > 0) return `${hours}h ${mins % 60}m`
  return `${mins}m`
}
function durationClass(inc) {
  if (!inc?.resolved_at) return ''
  const hours = (new Date(inc.resolved_at) - new Date(inc.reported_at || inc.created_at)) / 3600000
  if (hours <= 4)  return 'dur-fast'
  if (hours <= 24) return 'dur-medium'
  return 'dur-slow'
}
const avgDuration = computed(() => {
  const valid = filteredIncidents.value.filter(i => i.resolved_at && (i.reported_at || i.created_at))
  if (!valid.length) return '—'
  const avgMs = valid.reduce((sum, i) =>
    sum + (new Date(i.resolved_at) - new Date(i.reported_at || i.created_at)), 0
  ) / valid.length
  const hours = Math.floor(avgMs / 3600000)
  const days  = Math.floor(hours / 24)
  if (days > 0)  return `${days}j ${hours % 24}h`
  if (hours > 0) return `${hours}h`
  return `${Math.floor(avgMs / 60000)}m`
})

function isNew(inc) {
  if (!inc.resolved_at) return false
  return (Date.now() - new Date(inc.resolved_at)) < 86400000
}
function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric' })
}
function openDetail(inc) {
  detailIncident.value = inc
  showDetailModal.value = true
}
async function reopenIncident(inc) {
  if (!confirm('Rouvrir cet incident et le remettre EN_ATTENTE ?')) return
  try {
    await axios.put(
      `${API}/incidents/${inc.id}/status`,
      { status: 'EN_ATTENTE' },
      { headers: { ...headers(), 'Content-Type': 'application/json' } }
    )
    incidents.value = incidents.value.filter(i => i.id !== inc.id)
  } catch (e) {
    alert('Erreur lors de la réouverture.')
  }
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }

.page-header { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 1rem; flex-wrap: wrap; gap: 12px; }
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; display: flex; align-items: center; gap: 8px; }
.title-icon { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; background: #d1fae5; color: #065f46; border-radius: 50%; font-size: 0.9rem; font-weight: 700; }
.page-sub { color: #94a3b8; font-size: 0.82rem; margin: 3px 0 0; }

.header-stats { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.stat-pill { display: flex; align-items: center; gap: 6px; background: #d1fae5; color: #065f46; padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; }
.stat-pill--week { background: #e0e7ff; color: #3730a3; }
.stat-dot { width: 7px; height: 7px; background: #10b981; border-radius: 50%; animation: pulse 1.8s infinite; }
@keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.6; transform: scale(1.3); } }

.chips-bar { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 0.75rem; }
.chip-label { font-size: 0.75rem; color: #94a3b8; }
.chip { display: inline-flex; align-items: center; gap: 5px; padding: 3px 10px; background: #eff6ff; color: #1a56db; border: 1px solid #bfdbfe; border-radius: 20px; font-size: 0.75rem; cursor: pointer; font-weight: 500; transition: all 0.15s; }
.chip:hover { background: #dbeafe; }
.chip-dot { width: 7px; height: 7px; border-radius: 50%; }
.chip-x { color: #93c5fd; margin-left: 2px; font-size: 0.7rem; }
.chip-clear { background: #f1f5f9; color: #64748b; border-color: #e2e8f0; }
.chip-clear:hover { background: #fee2e2; color: #991b1b; border-color: #fecaca; }

.filters-bar { display: flex; flex-direction: column; gap: 10px; margin-bottom: 1.25rem; }
.search-wrap { display: flex; align-items: center; gap: 8px; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; padding: 0 12px; }
.search-input { border: none; outline: none; font-size: 0.85rem; color: #374151; width: 100%; padding: 0.55rem 0; background: transparent; }
.search-clear { background: none; border: none; color: #94a3b8; cursor: pointer; font-size: 0.8rem; padding: 0; }
.search-clear:hover { color: #ef4444; }
.filter-row { display: flex; gap: 10px; flex-wrap: wrap; }
.filter-select { padding: 0.55rem 0.875rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.82rem; color: #374151; background: white; outline: none; cursor: pointer; flex: 1; min-width: 130px; }
.filter-select:focus { border-color: #1a56db; }

.empty-state { text-align: center; padding: 3rem 1rem; color: #94a3b8; background: white; border-radius: 12px; border: 1px solid #e2e8f0; }
.empty-icon { margin-bottom: 12px; }
.empty-state p { margin: 0 0 12px; font-size: 0.9rem; }
.btn-link { background: none; border: none; color: #1a56db; font-size: 0.85rem; cursor: pointer; text-decoration: underline; }
.spinner { width: 28px; height: 28px; margin: 0 auto 12px; border: 3px solid #e2e8f0; border-top-color: #1a56db; border-radius: 50%; animation: spin 0.7s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* Desktop table */
.desktop-only { display: block; }
.mobile-only { display: none; }

.table-container { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.table-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.table th { padding: 0.75rem 1rem; text-align: left; font-size: 0.7rem; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; background: #f8fafc; border-bottom: 1px solid #e2e8f0; white-space: nowrap; }
.table td { padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; vertical-align: middle; }
.table tr:hover td { background: #f8fafc; }
.row-new td { background: #f0fdf4 !important; }
.row-new:hover td { background: #dcfce7 !important; }

.inc-title-wrap { display: flex; align-items: center; gap: 6px; margin-bottom: 2px; }
.inc-title { font-weight: 500; color: #0f172a; margin: 0; }
.inc-desc { color: #94a3b8; font-size: 0.75rem; margin: 0; max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.muted { color: #64748b; }

.new-badge { background: #d1fae5; color: #065f46; font-size: 0.65rem; font-weight: 700; padding: 1px 6px; border-radius: 10px; white-space: nowrap; }
.tag { display: inline-flex; align-items: center; gap: 5px; background: #f1f5f9; color: #475569; padding: 2px 8px; border-radius: 4px; font-size: 0.72rem; white-space: nowrap; }
.tag-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.badge.RESOLU { background: #d1fae5; color: #065f46; padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; }
.agent-tag { display: inline-flex; align-items: center; gap: 6px; font-size: 0.78rem; color: #374151; }
.agent-avatar { width: 20px; height: 20px; background: #1e40af; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; color: white; font-size: 0.6rem; font-weight: 700; flex-shrink: 0; }
.resolved-date { color: #065f46; font-weight: 600; }
.duration-pill { display: inline-block; padding: 2px 8px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; white-space: nowrap; }
.dur-fast   { background: #d1fae5; color: #065f46; }
.dur-medium { background: #fef3c7; color: #92400e; }
.dur-slow   { background: #fee2e2; color: #991b1b; }

.action-btns { display: flex; gap: 6px; align-items: center; }
.btn-detail { padding: 4px 10px; background: #eff6ff; color: #1a56db; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; white-space: nowrap; }
.btn-detail:hover { background: #dbeafe; }
.btn-reopen { padding: 4px 10px; background: #fef3c7; color: #92400e; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; white-space: nowrap; }
.btn-reopen:hover { background: #fde68a; }
.summary-bar { display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; background: #f8fafc; }

/* Mobile cards */
.cards-mobile { display: flex; flex-direction: column; gap: 12px; }
.res-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1rem 1.25rem; cursor: pointer; }
.res-card:hover { background: #f8fafc; }
.card-new { background: #f0fdf4; border-color: #a7f3d0; }
.res-card-header { margin-bottom: 4px; }
.res-card-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
.res-card-actions { display: flex; gap: 8px; }
.res-card-actions .btn-detail,
.res-card-actions .btn-reopen { flex: 1; text-align: center; padding: 6px; }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 480px; max-width: 100%; display: flex; flex-direction: column; max-height: 90vh; }
.modal-detail { width: 560px; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; flex-shrink: 0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; flex-shrink: 0; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }
.detail-image { width: 100%; max-height: 220px; object-fit: cover; border-radius: 10px; }
.detail-grid { display: flex; flex-direction: column; }
.detail-row { display: flex; justify-content: space-between; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid #f1f5f9; gap: 12px; }
.detail-row:last-child { border-bottom: none; }
.detail-label { font-size: 0.72rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; min-width: 90px; padding-top: 2px; }
.detail-value { font-size: 0.85rem; color: #0f172a; text-align: right; }

/* Responsive */
@media (max-width: 1024px) { .col-agent { display: none; } .col-duration { display: none; } }
@media (max-width: 900px) { .col-zone { display: none; } }
@media (max-width: 768px) {
  .page { padding: 1rem; }
  .desktop-only { display: none !important; }
  .mobile-only { display: flex !important; }
  .filter-row { flex-direction: column; }
  .filter-select { width: 100%; }
}
@media (max-width: 480px) {
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; }
  .header-stats { width: 100%; }
}
</style>
<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Gestion des incidents</h1>
        <p class="page-sub">{{ filteredIncidents.length }} incident(s) trouvé(s)</p>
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
      <button v-if="filterStatus" class="chip" @click="filterStatus = ''">
        {{ statusLabel(filterStatus) }}
        <span class="chip-x">✕</span>
      </button>
      <button class="chip chip-clear" @click="clearFilters">Tout effacer</button>
    </div>

    <div class="filters-bar">
      <div class="search-wrap">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        <input v-model="search" type="text" placeholder="Rechercher par titre, catégorie ou zone..." class="search-input" />
        <button v-if="search" class="search-clear" @click="search = ''">✕</button>
      </div>
      <select v-model="filterStatus" class="filter-select">
        <option value="">Tous les statuts</option>
        <option value="EN_ATTENTE">En attente</option>
        <option value="VALIDE">Validé</option>
        <option value="EN_COURS">En cours</option>
        <option value="REJETE">Rejeté</option>
      </select>
      <select v-model="filterCategory" class="filter-select">
        <option value="">Toutes les catégories</option>
        <option v-for="cat in adminData.categories" :key="cat.id" :value="String(cat.id)">
          {{ cat.name }}
        </option>
      </select>
      <select v-model="filterZone" class="filter-select">
        <option value="">Toutes les zones</option>
        <option v-for="zone in adminData.zones" :key="zone.id" :value="String(zone.id)">
          {{ zone.name }}
        </option>
      </select>
    </div>

    <div v-if="loading" class="empty-state">Chargement...</div>
    <div v-else-if="filteredIncidents.length === 0" class="empty-state">
      <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#cbd5e1" stroke-width="1.5" style="margin-bottom:12px"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
      <p>Aucun incident trouvé.</p>
      <button v-if="hasActiveFilters" class="btn-link" @click="clearFilters">Effacer les filtres</button>
    </div>

    <div v-else class="table-container">
      <div class="table-scroll">
        <table class="table">
          <thead>
            <tr>
              <th>#</th>
              <th>Titre</th>
              <th class="col-category">Catégorie</th>
              <th class="col-zone">Zone</th>
              <th class="col-user">Signalé par</th>
              <th>Statut</th>
              <th class="col-date">Dernière mise à jour</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="inc in filteredIncidents" :key="inc.id" @click="openDetail(inc)" style="cursor:pointer">
              <td class="id-cell">#{{ inc.id }}</td>
              <td>
                <p class="inc-title">{{ inc.title }}</p>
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
              <td><span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span></td>
              <td class="col-date muted">{{ formatDate(inc.updated_at) }}</td>
              <td>
                <div class="action-btns" @click.stop>
                  <select :value="inc.status" @change="updateStatus(inc.id, $event.target.value)" class="status-select">
                    <option value="EN_ATTENTE">En attente</option>
                    <option value="VALIDE">Valider</option>
                    <option value="EN_COURS">En cours</option>
                    <option value="REJETE">Rejeter</option>
                  </select>
                  <template v-if="inc.assigned_agent_id">
                    <button class="btn-cancel-assign" @click="unassignIncident(inc)">Annuler</button>
                  </template>
                  <template v-else>
                    <button class="btn-assign" @click="openAssign(inc)">Assigner</button>
                  </template>
                  <button class="btn-delete" @click="deleteIncident(inc.id)">✕</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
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
              <span class="detail-value">{{ detailIncident?.category?.name || '—' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Zone</span>
              <span class="detail-value">{{ detailIncident?.zone?.name || '—' }}</span>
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
              <span class="detail-value">{{ formatDate(detailIncident?.updated_at) }}</span>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showDetailModal = false">Fermer</button>
        </div>
      </div>
    </div>

    <!-- Modal Assigner -->
    <div v-if="showAssignModal" class="modal-overlay" @click.self="showAssignModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>Assigner l'incident #{{ assigningIncident?.id }}</h3>
          <button class="close-btn" @click="showAssignModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="field">
            <label>Sélectionner un agent</label>
            <select v-model="selectedAgent">
              <option value="">-- Choisir un agent --</option>
              <option v-for="a in agents" :key="a.id" :value="a.id">{{ a.name }}</option>
            </select>
          </div>
          <div class="field">
            <label>Note (optionnel)</label>
            <textarea v-model="assignNote" rows="3" placeholder="Instructions pour l'agent..."></textarea>
          </div>
          <div v-if="assignError" class="error-msg">{{ assignError }}</div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showAssignModal = false">Annuler</button>
          <button class="btn-primary" @click="confirmAssign" :disabled="!selectedAgent">Assigner</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import { useAdminDataStore } from '@/stores/adminData'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const adminData = useAdminDataStore()

const incidents = ref([])
const agents = ref([])
const loading = ref(true)
const search = ref('')
const filterStatus = ref('')
const filterCategory = ref('')
const filterZone = ref('')

const showAssignModal = ref(false)
const assigningIncident = ref(null)
const selectedAgent = ref('')
const assignNote = ref('')
const assignError = ref('')
const showDetailModal = ref(false)
const detailIncident = ref(null)

const API = 'http://localhost:8000/api'
const headers = () => ({ Authorization: `Bearer ${auth.token}`, Accept: 'application/json' })

// Seed filters from route query on load
onMounted(async () => {
  if (route.query.category_id) filterCategory.value = String(route.query.category_id)
  if (route.query.zone_id)     filterZone.value     = String(route.query.zone_id)
  if (route.query.status)      filterStatus.value   = route.query.status

  if (!adminData.loaded) await adminData.fetchAll()

  try {
    const [incRes, userRes] = await Promise.all([
      axios.get(`${API}/incidents`, { headers: headers() }),
      axios.get(`${API}/users`,     { headers: headers() }),
    ])
    incidents.value = incRes.data.data || incRes.data
    agents.value = (userRes.data.data || userRes.data).filter(u => u.role === 'agent')
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})


watch([filterCategory, filterZone, filterStatus], () => {
  const query = {}
  if (filterCategory.value) query.category_id = filterCategory.value
  if (filterZone.value)     query.zone_id = filterZone.value
  if (filterStatus.value)   query.status = filterStatus.value
  router.replace({ query })
})


watch(() => route.query, (q) => {
  if (q.category_id !== undefined) filterCategory.value = String(q.category_id || '')
  if (q.zone_id     !== undefined) filterZone.value     = String(q.zone_id || '')
  if (q.status      !== undefined) filterStatus.value   = q.status || ''
}, { deep: true })

const hasActiveFilters = computed(() =>
  !!filterCategory.value || !!filterZone.value || !!filterStatus.value || !!search.value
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

function clearFilters() {
  search.value = ''
  filterStatus.value = ''
  filterCategory.value = ''
  filterZone.value = ''
}

const filteredIncidents = computed(() =>
  incidents.value.filter(i => {
    if (i.status === 'RESOLU') return false  // ← exclude resolved incidents
    const q = search.value.toLowerCase()
    const matchSearch =
      !q ||
      i.title?.toLowerCase().includes(q) ||
      i.category?.name?.toLowerCase().includes(q) ||
      i.zone?.name?.toLowerCase().includes(q) ||
      i.description?.toLowerCase().includes(q)
    const matchStatus   = !filterStatus.value   || i.status === filterStatus.value
    const matchCat      = !filterCategory.value || String(i.category_id) === filterCategory.value
    const matchZone     = !filterZone.value     || String(i.zone_id)     === filterZone.value
    return matchSearch && matchStatus && matchCat && matchZone
  })
)

function statusLabel(s) {
  return { EN_ATTENTE: 'En attente', EN_COURS: 'En cours', RESOLU: 'Résolu', REJETE: 'Rejeté', VALIDE: 'Validé' }[s] || s
}

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('fr-FR') : '—'
}

function openDetail(inc) {
  detailIncident.value = inc
  showDetailModal.value = true
}

async function updateStatus(id, status) {
  try {
    await axios.put(`${API}/incidents/${id}/status`, { status }, {
      headers: { ...headers(), 'Content-Type': 'application/json' }
    })
    const idx = incidents.value.findIndex(i => i.id === id)
    if (idx !== -1) {
      incidents.value[idx].status = status
      incidents.value[idx].updated_at = new Date().toISOString() // ← bump timestamp
    }
  } catch (e) {
    alert('Erreur lors du changement de statut.')
  }
}

function openAssign(inc) {
  assigningIncident.value = inc
  selectedAgent.value = ''
  assignNote.value = ''
  assignError.value = ''
  showAssignModal.value = true
}

async function confirmAssign() {
  assignError.value = ''
  try {
    await axios.post(
      `${API}/incidents/${assigningIncident.value.id}/assign`,
      { agent_id: selectedAgent.value, note: assignNote.value },
      { headers: { ...headers(), 'Content-Type': 'application/json' } }
    )
    const idx = incidents.value.findIndex(i => i.id === assigningIncident.value.id)
    if (idx !== -1) {
      incidents.value[idx].status = 'VALIDE'
      incidents.value[idx].assigned_agent_id = selectedAgent.value
      incidents.value[idx].updated_at = new Date().toISOString() // ← bump timestamp
    }
    showAssignModal.value = false
  } catch (e) {
    assignError.value = e.response?.data?.message || "Erreur lors de l'assignation."
  }
}

async function unassignIncident(inc) {
  if (!confirm('Annuler l\'assignation de cet incident ?')) return
  try {
    await axios.post(
      `${API}/incidents/${inc.id}/unassign`,
      {},
      { headers: { ...headers(), 'Content-Type': 'application/json' } }
    )
    const idx = incidents.value.findIndex(i => i.id === inc.id)
    if (idx !== -1) {
      incidents.value[idx].assigned_agent_id = null
      incidents.value[idx].status = 'EN_ATTENTE'
      incidents.value[idx].updated_at = new Date().toISOString()
    }
  } catch (e) {
    alert("Erreur lors de l'annulation de l'assignation.")
  }
}

async function deleteIncident(id) {
  if (!confirm('Supprimer cet incident ?')) return
  try {
    await axios.delete(`${API}/incidents/${id}`, { headers: headers() })
    incidents.value = incidents.value.filter(i => i.id !== id)
  } catch (e) {
    alert('Erreur lors de la suppression.')
  }
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.82rem; margin: 3px 0 0; }

/* Chips */
.chips-bar { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 0.75rem; }
.chip-label { font-size: 0.75rem; color: #94a3b8; }
.chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  background: #eff6ff;
  color: #1a56db;
  border: 1px solid #bfdbfe;
  border-radius: 20px;
  font-size: 0.75rem;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.15s;
}
.chip:hover { background: #dbeafe; }
.chip-dot { width: 7px; height: 7px; border-radius: 50%; }
.chip-x { color: #93c5fd; margin-left: 2px; font-size: 0.7rem; }
.chip-clear { background: #f1f5f9; color: #64748b; border-color: #e2e8f0; }
.chip-clear:hover { background: #fee2e2; color: #991b1b; border-color: #fecaca; }

/* Filters */
.filters-bar { display: flex; gap: 10px; margin-bottom: 1.25rem; flex-wrap: wrap; }
.search-wrap { display: flex; align-items: center; gap: 8px; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; padding: 0 12px; flex: 1; min-width: 220px; }
.search-input { border: none; outline: none; font-size: 0.85rem; color: #374151; width: 100%; padding: 0.55rem 0; background: transparent; }
.search-clear { background: none; border: none; color: #94a3b8; cursor: pointer; font-size: 0.8rem; padding: 0; flex-shrink: 0; }
.search-clear:hover { color: #ef4444; }
.filter-select { padding: 0.55rem 0.875rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.82rem; color: #374151; background: white; outline: none; cursor: pointer; }
.filter-select:focus { border-color: #1a56db; }

/* Empty */
.empty-state { text-align: center; padding: 3rem 1rem; color: #94a3b8; background: white; border-radius: 12px; border: 1px solid #e2e8f0; }
.empty-state p { margin: 0 0 12px; font-size: 0.9rem; }
.btn-link { background: none; border: none; color: #1a56db; font-size: 0.85rem; cursor: pointer; text-decoration: underline; }

/* Table */
.table-container { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.table-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.table th { padding: 0.75rem 1rem; text-align: left; font-size: 0.7rem; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; background: #f8fafc; border-bottom: 1px solid #e2e8f0; white-space: nowrap; }
.table td { padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; vertical-align: middle; }
.table tr:hover td { background: #f8fafc; }

.id-cell { color: #94a3b8; font-size: 0.75rem; white-space: nowrap; }
.inc-title { font-weight: 500; color: #0f172a; margin: 0 0 2px; }
.inc-desc { color: #94a3b8; font-size: 0.75rem; margin: 0; max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.muted { color: #64748b; }

.tag { display: inline-flex; align-items: center; gap: 5px; background: #f1f5f9; color: #475569; padding: 2px 8px; border-radius: 4px; font-size: 0.72rem; white-space: nowrap; }
.tag-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }

.badge { padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; white-space: nowrap; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }

.action-btns { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.status-select { padding: 4px 6px; border: 1px solid #e2e8f0; border-radius: 6px; font-size: 0.75rem; color: #374151; background: white; outline: none; }
.btn-assign { padding: 4px 10px; background: #eff6ff; color: #1a56db; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; white-space: nowrap; }
.btn-delete { padding: 4px 8px; background: #fee2e2; color: #991b1b; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 480px; max-width: 100%; display: flex; flex-direction: column; max-height: 90vh; }
.modal-detail { width: 560px; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; flex-shrink: 0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; flex-shrink: 0; }
.field { display: flex; flex-direction: column; gap: 5px; }
.field label { font-size: 0.78rem; font-weight: 600; color: #374151; }
.field select, .field textarea { padding: 0.55rem 0.75rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; outline: none; resize: vertical; font-family: inherit; }
.field select:focus, .field textarea:focus { border-color: #1a56db; }
.error-msg { background: #fef2f2; border: 1px solid #fecaca; color: #dc2626; padding: 0.6rem; border-radius: 8px; font-size: 0.82rem; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }
.btn-primary { padding: 0.55rem 1.25rem; background: #1a56db; color: white; border: none; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }

.btn-cancel-assign {
  padding: 4px 10px;
  background: #fef3c7;
  color: #92400e;
  border: none;
  border-radius: 6px;
  font-size: 0.75rem;
  cursor: pointer;
  font-weight: 600;
  white-space: nowrap;
}
.btn-cancel-assign:hover {
  background: #fde68a;
}

.detail-image { width: 100%; max-height: 220px; object-fit: cover; border-radius: 10px; }
.detail-grid { display: flex; flex-direction: column; }
.detail-row { display: flex; justify-content: space-between; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid #f1f5f9; gap: 12px; }
.detail-row:last-child { border-bottom: none; }
.detail-label { font-size: 0.72rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; min-width: 90px; padding-top: 2px; }
.detail-value { font-size: 0.85rem; color: #0f172a; text-align: right; }

/* Responsive */
@media (max-width: 900px) { .col-zone { display: none; } }
@media (max-width: 768px) {
  .page { padding: 1rem; }
  .filters-bar { flex-direction: column; }
  .filter-select { width: 100%; }
  .col-user { display: none; }
  .col-date { display: none; }
  .col-category { display: none; }
  .table th:first-child, .table td:first-child { display: none; }
  .inc-desc { display: none; }
  .action-btns { flex-direction: column; align-items: stretch; gap: 4px; }
  .status-select, .btn-assign, .btn-delete { width: 100%; text-align: center; }
}
@media (max-width: 480px) {
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; }
}
</style>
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
        <input v-model="search" type="text" placeholder="Rechercher..." class="search-input" />
        <button v-if="search" class="search-clear" @click="search = ''">✕</button>
      </div>
      <div class="filter-row">
        <select v-model="filterStatus" class="filter-select">
          <option value="">Tous les statuts</option>
          <option value="EN_ATTENTE">En attente</option>
          <option value="VALIDE">Validé</option>
          <option value="EN_COURS">En cours</option>
          <option value="REJETE">Rejeté</option>
        </select>
        <select v-model="filterCategory" class="filter-select">
          <option value="">Toutes les catégories</option>
          <option v-for="cat in adminData.categories" :key="cat.id" :value="String(cat.id)">{{ cat.name }}</option>
        </select>
        <select v-model="filterZone" class="filter-select">
          <option value="">Toutes les zones</option>
          <option v-for="zone in adminData.zones" :key="zone.id" :value="String(zone.id)">{{ zone.name }}</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="empty-state">Chargement...</div>

    <div v-else-if="filteredIncidents.length === 0" class="empty-state">
      <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#cbd5e1" stroke-width="1.5" style="margin-bottom:12px"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
      <p>Aucun incident trouvé.</p>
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
              <th>Statut</th>
              <th class="col-uploads" title="Nombre de citoyens ayant signalé le même incident">Signalements</th>
              <th class="col-date">Mise à jour</th>
              <th class="col-agent">Agent</th>
              <th class="col-duration">En cours depuis</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="inc in filteredIncidents" :key="inc.id" @click="openDetail(inc)" style="cursor:pointer">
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
              <td class="col-uploads" @click.stop>
                <span v-if="uploadsCount(inc) > 1" class="uploads-pill uploads-many">
                  <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>
                  {{ uploadsCount(inc) }}
                </span>
                <span v-else class="uploads-pill uploads-one">1</span>
              </td>
              <td class="col-date muted">{{ formatDate(inc.updated_at) }}</td>
              <td class="col-agent">
                <span v-if="assignedAgent(inc)" class="agent-tag">
                  <span class="agent-avatar">{{ assignedAgentInitials(inc) }}</span>
                  {{ assignedAgent(inc) }}
                </span>
                <span v-else class="muted">—</span>
              </td>
              <td class="col-duration">
                <span v-if="inc.assigned_agent_id && (inc.status === 'EN_COURS' || inc.status === 'VALIDE')"
                  class="duration-pill" :class="activeDurationClass(inc)">
                  {{ activeDuration(inc) }}
                </span>
                <span v-else class="muted">—</span>
              </td>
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
                  <button class="btn-comment" @click="openComments(inc)">💬</button>
                  <button class="btn-delete" @click="deleteIncident(inc.id)">✕</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Mobile Cards -->
    <div v-if="!loading && filteredIncidents.length > 0" class="cards-mobile mobile-only">
      <div v-for="inc in filteredIncidents" :key="inc.id" class="inc-card" @click="openDetail(inc)">
        <div class="inc-card-top">
          <div class="inc-card-title-row">
            <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
            <span v-if="uploadsCount(inc) > 1" class="uploads-pill uploads-many" style="font-size:0.68rem">
              👥 {{ uploadsCount(inc) }}
            </span>
          </div>
          <p class="inc-title" style="margin:6px 0 2px">{{ inc.title }}</p>
          <p class="inc-desc" style="margin:0">{{ inc.description }}</p>
        </div>
        <div class="inc-card-meta">
          <span v-if="inc.category" class="tag">
            <span class="tag-dot" :style="{ background: inc.category.color || '#94a3b8' }"></span>
            {{ inc.category.name }}
          </span>
          <span v-if="inc.zone" class="muted" style="font-size:0.75rem">{{ inc.zone.name }}</span>
          <span v-if="assignedAgent(inc)" class="agent-tag" style="font-size:0.75rem">
            <span class="agent-avatar" style="width:18px;height:18px;font-size:0.55rem">{{ assignedAgentInitials(inc) }}</span>
            {{ assignedAgent(inc) }}
          </span>
        </div>
        <div class="inc-card-actions" @click.stop>
          <select :value="inc.status" @change="updateStatus(inc.id, $event.target.value)" class="status-select" style="flex:1">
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
          <button class="btn-comment" @click="openComments(inc)">💬</button>
          <button class="btn-delete" @click="deleteIncident(inc.id)">✕</button>
        </div>
      </div>
    </div>

    <!-- Modal Détail -->
    <div v-if="showDetailModal" class="modal-overlay" @click.self="showDetailModal = false">
      <div class="modal modal-detail">
        <div class="modal-header">
          <h3>Détail de l'incident</h3>
          <button class="close-btn" @click="showDetailModal = false">✕</button>
        </div>
        <div class="modal-body">
          <img v-if="detailIncident?.image_url" :src="detailIncident.image_url" class="detail-image" alt="photo" />
          <div class="detail-grid">
            <div class="detail-row"><span class="detail-label">Titre</span><span class="detail-value">{{ detailIncident?.title }}</span></div>
            <div class="detail-row"><span class="detail-label">Description</span><span class="detail-value">{{ detailIncident?.description }}</span></div>
            <div class="detail-row"><span class="detail-label">Statut</span><span :class="['badge', detailIncident?.status]">{{ statusLabel(detailIncident?.status) }}</span></div>
            <div class="detail-row"><span class="detail-label">Catégorie</span><span class="detail-value">{{ detailIncident?.category?.name || '—' }}</span></div>
            <div class="detail-row"><span class="detail-label">Zone</span><span class="detail-value">{{ detailIncident?.zone?.name || '—' }}</span></div>
            <div class="detail-row"><span class="detail-label">Signalé par</span><span class="detail-value">{{ detailIncident?.user?.name || '—' }}</span></div>
            <div class="detail-row" v-if="detailIncident">
              <span class="detail-label">Signalements</span>
              <span class="detail-value">
                <span :class="uploadsCount(detailIncident) > 1 ? 'uploads-pill uploads-many' : 'uploads-pill uploads-one'">
                  {{ uploadsCount(detailIncident) }} citoyen(s)
                </span>
              </span>
            </div>
            <div class="detail-row"><span class="detail-label">Adresse</span><span class="detail-value">{{ detailIncident?.address || '—' }}</span></div>
            <div class="detail-row"><span class="detail-label">Date</span><span class="detail-value">{{ formatDate(detailIncident?.updated_at) }}</span></div>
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
          <h3>Assigner l'incident</h3>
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

    <!-- Modal Commentaires -->
    <div v-if="showCommentModal" class="modal-overlay" @click.self="closeComments">
      <div class="modal">
        <div class="modal-header">
          <div>
            <h3>Commentaires</h3>
            <p class="modal-sub">{{ activeIncident?.title }}</p>
          </div>
          <button class="close-btn" @click="closeComments">✕</button>
        </div>
        <div class="comments-list">
          <div v-if="loadingComments" class="empty-state" style="padding:1rem">Chargement...</div>
          <div v-else-if="comments.length === 0" class="empty-state" style="padding:1rem">Aucun commentaire.</div>
          <div v-else>
            <div v-for="c in comments" :key="c.id" class="comment-item">
              <div class="comment-avatar" :class="c.user?.role === 'admin' ? 'avatar-admin' : 'avatar-agent'">
                {{ initials(c.user?.name) }}
              </div>
              <div class="comment-content">
                <div class="comment-header">
                  <span class="comment-author">{{ c.user?.name }}</span>
                  <span class="role-badge" :class="c.user?.role">{{ c.user?.role }}</span>
                  <span class="comment-date">{{ formatDate(c.created_at) }}</span>
                </div>
                <p class="comment-text">{{ c.content }}</p>
                <button v-if="c.user?.id === auth.user?.id" class="btn-delete-comment" @click="deleteComment(c.id)">Supprimer</button>
              </div>
            </div>
          </div>
        </div>
        <div class="comment-form">
          <textarea v-model="newComment" rows="3" placeholder="Ajouter un commentaire admin..." class="comment-input"></textarea>
          <div v-if="commentError" class="error-msg">{{ commentError }}</div>
          <div class="comment-form-footer">
            <span class="comment-hint">Visible par l'agent assigné</span>
            <button class="btn-submit" @click="submitComment" :disabled="!newComment.trim() || submitting">
              <span v-if="submitting">Envoi...</span>
              <span v-else>Envoyer</span>
            </button>
          </div>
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
const uploadsMap = ref({})

const showAssignModal = ref(false)
const assigningIncident = ref(null)
const selectedAgent = ref('')
const assignNote = ref('')
const assignError = ref('')
const showDetailModal = ref(false)
const detailIncident = ref(null)

const showCommentModal = ref(false)
const activeIncident = ref(null)
const comments = ref([])
const loadingComments = ref(false)
const newComment = ref('')
const commentError = ref('')
const submitting = ref(false)

const API = 'http://localhost:8000/api'
const headers = () => ({ Authorization: `Bearer ${auth.token}`, Accept: 'application/json' })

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
    buildUploadsMap(incidents.value)
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

function buildUploadsMap(list) {
  const map = {}
  list.forEach(inc => { map[inc.id] = 1 })
  list.forEach(inc => {
    if (inc.parent_incident_id && map[inc.parent_incident_id] !== undefined) {
      map[inc.parent_incident_id]++
    }
  })
  uploadsMap.value = map
}

function uploadsCount(inc) {
  if (inc.parent_incident_id) return uploadsMap.value[inc.parent_incident_id] ?? 1
  return uploadsMap.value[inc.id] ?? 1
}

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
    if (i.status === 'RESOLU') return false
    const q = search.value.toLowerCase()
    const matchSearch = !q || i.title?.toLowerCase().includes(q) || i.category?.name?.toLowerCase().includes(q) || i.zone?.name?.toLowerCase().includes(q) || i.description?.toLowerCase().includes(q)
    const matchStatus = !filterStatus.value   || i.status === filterStatus.value
    const matchCat    = !filterCategory.value || String(i.category_id) === filterCategory.value
    const matchZone   = !filterZone.value     || String(i.zone_id)     === filterZone.value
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
      incidents.value[idx].updated_at = new Date().toISOString()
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
      incidents.value[idx].updated_at = new Date().toISOString()
    }
    showAssignModal.value = false
  } catch (e) {
    assignError.value = e.response?.data?.message || "Erreur lors de l'assignation."
  }
}

async function unassignIncident(inc) {
  if (!confirm("Annuler l'assignation de cet incident ?")) return
  try {
    await axios.post(`${API}/incidents/${inc.id}/unassign`, {}, {
      headers: { ...headers(), 'Content-Type': 'application/json' }
    })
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

function assignedAgent(inc) {
  return agents.value.find(a => a.id === inc.assigned_agent_id)?.name || ''
}
function assignedAgentInitials(inc) {
  return assignedAgent(inc).split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2)
}
function activeDuration(inc) {
  const start = new Date(inc.assigned_at || inc.updated_at)
  const diffMs = Date.now() - start
  if (diffMs < 0) return '—'
  const mins  = Math.floor(diffMs / 60000)
  const hours = Math.floor(mins / 60)
  const days  = Math.floor(hours / 24)
  if (days > 0)  return `${days}j ${hours % 24}h`
  if (hours > 0) return `${hours}h ${mins % 60}m`
  return `${mins}m`
}
function activeDurationClass(inc) {
  const hours = (Date.now() - new Date(inc.assigned_at || inc.updated_at)) / 3600000
  if (hours <= 24) return 'dur-fast'
  if (hours <= 72) return 'dur-medium'
  return 'dur-slow'
}

async function deleteIncident(id) {
  if (!confirm('Supprimer cet incident ?')) return
  try {
    await axios.delete(`${API}/incidents/${id}`, { headers: headers() })
    incidents.value = incidents.value.filter(i => i.id !== id)
    buildUploadsMap(incidents.value)
  } catch (e) {
    alert('Erreur lors de la suppression.')
  }
}

async function openComments(inc) {
  activeIncident.value = inc
  showCommentModal.value = true
  comments.value = []
  newComment.value = ''
  commentError.value = ''
  loadingComments.value = true
  try {
    const res = await axios.get(`${API}/incidents/${inc.id}/comments`, { headers: headers() })
    comments.value = res.data
  } catch (e) {
    commentError.value = 'Impossible de charger les commentaires.'
  } finally {
    loadingComments.value = false
  }
}

function closeComments() {
  showCommentModal.value = false
  activeIncident.value = null
  comments.value = []
  newComment.value = ''
}

async function submitComment() {
  commentError.value = ''
  submitting.value = true
  try {
    const res = await axios.post(
      `${API}/incidents/${activeIncident.value.id}/comments`,
      { content: newComment.value },
      { headers: { ...headers(), 'Content-Type': 'application/json' } }
    )
    comments.value.push(res.data.comment)
    newComment.value = ''
  } catch (e) {
    commentError.value = e.response?.data?.message || "Erreur lors de l'envoi."
  } finally {
    submitting.value = false
  }
}

async function deleteComment(id) {
  if (!confirm('Supprimer ce commentaire ?')) return
  try {
    await axios.delete(`${API}/comments/${id}`, { headers: headers() })
    comments.value = comments.value.filter(c => c.id !== id)
  } catch (e) {
    alert('Erreur lors de la suppression.')
  }
}

function initials(name) {
  return name?.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) || '?'
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; flex-wrap: wrap; gap: 10px; }
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.82rem; margin: 3px 0 0; }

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
.search-clear { background: none; border: none; color: #94a3b8; cursor: pointer; font-size: 0.8rem; padding: 0; flex-shrink: 0; }
.search-clear:hover { color: #ef4444; }
.filter-row { display: flex; gap: 10px; flex-wrap: wrap; }
.filter-select { padding: 0.55rem 0.875rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.82rem; color: #374151; background: white; outline: none; cursor: pointer; flex: 1; min-width: 130px; }
.filter-select:focus { border-color: #1a56db; }

.empty-state { text-align: center; padding: 3rem 1rem; color: #94a3b8; background: white; border-radius: 12px; border: 1px solid #e2e8f0; }
.empty-state p { margin: 0 0 12px; font-size: 0.9rem; }
.btn-link { background: none; border: none; color: #1a56db; font-size: 0.85rem; cursor: pointer; text-decoration: underline; }

/* Desktop table */
.desktop-only { display: block; }
.mobile-only { display: none; }

.table-container { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.table-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.table th { padding: 0.75rem 1rem; text-align: left; font-size: 0.7rem; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; background: #f8fafc; border-bottom: 1px solid #e2e8f0; white-space: nowrap; }
.table td { padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; vertical-align: middle; }
.table tr:hover td { background: #f8fafc; }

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

.col-uploads { text-align: center; }
.uploads-pill { display: inline-flex; align-items: center; gap: 4px; padding: 3px 9px; border-radius: 20px; font-size: 0.72rem; font-weight: 700; }
.uploads-one  { background: #f1f5f9; color: #64748b; }
.uploads-many { background: #ede9fe; color: #5b21b6; }

.action-btns { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.status-select { padding: 4px 6px; border: 1px solid #e2e8f0; border-radius: 6px; font-size: 0.75rem; color: #374151; background: white; outline: none; }
.btn-assign { padding: 4px 10px; background: #eff6ff; color: #1a56db; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; white-space: nowrap; }
.btn-delete { padding: 4px 8px; background: #fee2e2; color: #991b1b; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; }
.btn-cancel-assign { padding: 4px 10px; background: #fef3c7; color: #92400e; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; white-space: nowrap; }
.btn-comment { padding: 4px 8px; background: #f1f5f9; color: #374151; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; }

.agent-tag { display: inline-flex; align-items: center; gap: 6px; font-size: 0.78rem; color: #374151; }
.agent-avatar { width: 20px; height: 20px; background: #1e40af; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; color: white; font-size: 0.6rem; font-weight: 700; flex-shrink: 0; }

.duration-pill { display: inline-block; padding: 2px 8px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; white-space: nowrap; }
.dur-fast   { background: #d1fae5; color: #065f46; }
.dur-medium { background: #fef3c7; color: #92400e; }
.dur-slow   { background: #fee2e2; color: #991b1b; }

/* Mobile cards */
.cards-mobile { display: flex; flex-direction: column; gap: 12px; }
.inc-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1rem 1.25rem; cursor: pointer; }
.inc-card:hover { background: #f8fafc; }
.inc-card-top { margin-bottom: 10px; }
.inc-card-title-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 4px; }
.inc-card-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
.inc-card-actions { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
.inc-card-actions .status-select { flex: 1; min-width: 100px; }

/* Modals */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 480px; max-width: 100%; display: flex; flex-direction: column; max-height: 90vh; }
.modal-detail { width: 560px; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; flex-shrink: 0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; flex-shrink: 0; }
.modal-sub { font-size: 0.78rem; color: #94a3b8; margin: 3px 0 0; }
.field { display: flex; flex-direction: column; gap: 5px; }
.field label { font-size: 0.78rem; font-weight: 600; color: #374151; }
.field select, .field textarea { padding: 0.55rem 0.75rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; outline: none; resize: vertical; font-family: inherit; }
.field select:focus, .field textarea:focus { border-color: #1a56db; }
.error-msg { background: #fef2f2; border: 1px solid #fecaca; color: #dc2626; padding: 0.6rem; border-radius: 8px; font-size: 0.82rem; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }
.btn-primary { padding: 0.55rem 1.25rem; background: #1a56db; color: white; border: none; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }

.detail-image { width: 100%; max-height: 220px; object-fit: cover; border-radius: 10px; }
.detail-grid { display: flex; flex-direction: column; }
.detail-row { display: flex; justify-content: space-between; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid #f1f5f9; gap: 12px; }
.detail-row:last-child { border-bottom: none; }
.detail-label { font-size: 0.72rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; min-width: 90px; padding-top: 2px; }
.detail-value { font-size: 0.85rem; color: #0f172a; text-align: right; }

.comments-list { flex: 1; overflow-y: auto; padding: 1rem 1.5rem; display: flex; flex-direction: column; gap: 12px; min-height: 120px; max-height: 300px; }
.comment-item { display: flex; gap: 10px; }
.comment-avatar { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 0.7rem; font-weight: 700; flex-shrink: 0; }
.avatar-agent { background: #eff6ff; color: #1a56db; }
.avatar-admin { background: #f0fdf4; color: #065f46; }
.comment-content { flex: 1; }
.comment-header { display: flex; align-items: center; gap: 6px; margin-bottom: 3px; flex-wrap: wrap; }
.comment-author { font-size: 0.82rem; font-weight: 600; color: #0f172a; }
.comment-date { font-size: 0.72rem; color: #94a3b8; }
.role-badge { font-size: 0.65rem; font-weight: 700; padding: 1px 7px; border-radius: 10px; }
.role-badge.agent { background: #e0e7ff; color: #3730a3; }
.role-badge.admin { background: #d1fae5; color: #065f46; }
.comment-text { font-size: 0.83rem; color: #374151; line-height: 1.5; margin: 0 0 4px; }
.btn-delete-comment { background: none; border: none; color: #ef4444; font-size: 0.72rem; cursor: pointer; padding: 0; }
.comment-form { border-top: 1px solid #e2e8f0; padding: 1rem 1.5rem; }
.comment-input { width: 100%; padding: 0.65rem 0.875rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; font-family: 'Segoe UI', sans-serif; outline: none; resize: vertical; box-sizing: border-box; }
.comment-input:focus { border-color: #1a56db; }
.comment-form-footer { display: flex; align-items: center; justify-content: space-between; margin-top: 8px; }
.comment-hint { font-size: 0.75rem; color: #94a3b8; }
.btn-submit { padding: 0.5rem 1.25rem; background: #1a56db; color: white; border: none; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; }
.btn-submit:disabled { opacity: 0.5; cursor: not-allowed; }

/* Responsive */
@media (max-width: 1024px) {
  .col-duration { display: none; }
}
@media (max-width: 900px) {
  .col-agent { display: none; }
  .col-zone { display: none; }
}
@media (max-width: 768px) {
  .page { padding: 1rem; }
  .desktop-only { display: none !important; }
  .mobile-only { display: flex !important; }
}
@media (max-width: 480px) {
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; }
  .filter-row { flex-direction: column; }
  .filter-select { width: 100%; }
}
</style>
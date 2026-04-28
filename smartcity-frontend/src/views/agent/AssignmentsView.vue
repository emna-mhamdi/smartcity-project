<template>
  <div class="page">
    <h1>Mes Assignments</h1>

    <div v-if="error" class="error-banner">{{ error }}</div>

    <div class="filters-bar">
      <div class="search-wrap">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        <input v-model="search" type="text" placeholder="Rechercher par titre, zone ou catégorie..." class="search-input" />
      </div>

      <div class="selects-row">
        <select v-model="filterZone" class="filter-select">
          <option value="">Toutes les zones</option>
          <option v-for="zone in adminData.zones" :key="zone.id" :value="String(zone.id)">
            {{ zone.name }}
          </option>
        </select>

        <select v-model="filterCategory" class="filter-select">
          <option value="">Toutes les catégories</option>
          <option v-for="cat in adminData.categories" :key="cat.id" :value="String(cat.id)">
            {{ cat.name }}
          </option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="empty">Chargement...</div>
    <div v-else-if="filteredIncidents.length === 0" class="empty">Aucun incident assigné.</div>

    <template v-else>
      <!-- Desktop table -->
      <div class="table-container desktop-table">
        <table class="table">
          <thead>
            <tr>
              <th>Titre</th>
              <th>Catégorie</th>
              <th>Statut</th>
              <th>Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="inc in filteredIncidents" :key="inc.id" @click="openDetail(inc)" style="cursor:pointer">
              <td>{{ inc.title }}</td>
              <td>{{ inc.category?.name }}</td>
              <td><span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span></td>
              <td>{{ formatDate(inc.created_at) }}</td>
              <td>
                <div class="action-btns">
                  <button v-if="inc.status === 'EN_ATTENTE' || inc.status === 'VALIDE'"
                    class="btn" @click.stop="updateStatus(inc.id, 'EN_COURS')">
                    Démarrer
                  </button>
                  <button v-if="inc.status === 'EN_COURS'"
                    class="btn success" @click.stop="updateStatus(inc.id, 'RESOLU')">
                    Résoudre
                  </button>
                  <button class="btn comment-btn" @click.stop="openComments(inc)">
                    💬 Commenter
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Mobile cards -->
      <div class="mobile-cards">
        <div v-for="inc in filteredIncidents" :key="inc.id" class="mobile-card" @click="openDetail(inc)">
          <div class="mobile-card-top">
            <div class="mobile-card-info">
              <p class="mobile-card-title">{{ inc.title }}</p>
              <p class="mobile-card-meta">{{ inc.category?.name }} · {{ formatDate(inc.created_at) }}</p>
            </div>
            <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
          </div>
          <div class="action-btns mobile-actions" @click.stop>
            <button v-if="inc.status === 'EN_ATTENTE' || inc.status === 'VALIDE'"
              class="btn" @click="updateStatus(inc.id, 'EN_COURS')">
              Démarrer
            </button>
            <button v-if="inc.status === 'EN_COURS'"
              class="btn success" @click="updateStatus(inc.id, 'RESOLU')">
              Résoudre
            </button>
            <button class="btn comment-btn" @click="openComments(inc)">
              💬 Commenter
            </button>
          </div>
        </div>
      </div>
    </template>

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

    <!-- Modal Commentaires -->
    <div v-if="showCommentModal" class="modal-overlay" @click.self="closeComments">
      <div class="modal">
        <div class="modal-header">
          <div>
            <h3>Commentaires — #{{ activeIncident?.id }}</h3>
            <p class="modal-sub">{{ activeIncident?.title }}</p>
          </div>
          <button class="close-btn" @click="closeComments">✕</button>
        </div>

        <div class="comments-list">
          <div v-if="loadingComments" class="empty">Chargement des commentaires...</div>
          <div v-else-if="comments.length === 0" class="empty">Aucun commentaire.</div>
          <div v-else>
            <div v-for="c in comments" :key="c.id" class="comment-item">
              <div class="comment-avatar">{{ initials(c.user?.name) }}</div>
              <div class="comment-content">
                <div class="comment-header">
                  <span class="comment-author">{{ c.user?.name }}</span>
                  <span class="comment-date">{{ formatDate(c.created_at) }}</span>
                </div>
                <p class="comment-text">{{ c.content }}</p>
                <button v-if="c.user?.id === auth.user?.id"
                  class="btn-delete-comment" @click="deleteComment(c.id)">
                  Supprimer
                </button>
              </div>
            </div>
          </div>
        </div>

        <div class="comment-form">
          <textarea
            v-model="newComment"
            rows="3"
            placeholder="Ajouter un commentaire technique..."
            class="comment-input"
          ></textarea>
          <div v-if="commentError" class="error-msg">{{ commentError }}</div>
          <div class="comment-form-footer">
            <span class="comment-hint">Visible par l'admin</span>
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
import axios from 'axios'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useAdminDataStore } from '@/stores/adminData'

const adminData = useAdminDataStore()
const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const loading = ref(true)
const error = ref(null)
const search = ref('')
const incidents = ref([])

const showDetailModal = ref(false)
const detailIncident = ref(null)

const showCommentModal = ref(false)
const activeIncident = ref(null)
const comments = ref([])
const loadingComments = ref(false)
const newComment = ref('')
const commentError = ref('')
const submitting = ref(false)

const filterCategory = ref('')
const filterZone = ref('')

const filteredIncidents = computed(() =>
  incidents.value.filter(i => {
    const q = search.value.toLowerCase()
    const matchSearch =
      !q ||
      i.title?.toLowerCase().includes(q) ||
      i.category?.name?.toLowerCase().includes(q) ||
      i.zone?.name?.toLowerCase().includes(q)
    const matchCat  = !filterCategory.value || String(i.category_id) === filterCategory.value
    const matchZone = !filterZone.value     || String(i.zone_id)     === filterZone.value
    return matchSearch && matchCat && matchZone
  })
)

const API = 'http://localhost:8000/api'

const headers = computed(() => ({
  Authorization: `Bearer ${auth.token}`,
  Accept: 'application/json',
}))

onMounted(async () => {
  if (!adminData.loaded) await adminData.fetchAll()
  if (route.query.category_id) filterCategory.value = String(route.query.category_id)
  if (route.query.zone_id)     filterZone.value     = String(route.query.zone_id)

  try {
    const { data } = await axios.get(`${API}/my-assignments`, { headers: headers.value })
    const all = Array.isArray(data) ? data : (data?.data || [])
    incidents.value = all.filter(i => i.status !== 'RESOLU' && i.status !== 'REJETE')
  } catch (e) {
    error.value = e.response?.data?.message || 'Erreur lors du chargement.'
  } finally {
    loading.value = false
  }
})

watch(() => route.query, (q) => {
  filterCategory.value = q.category_id ? String(q.category_id) : ''
  filterZone.value     = q.zone_id     ? String(q.zone_id)     : ''
}, { deep: true })

function openDetail(inc) {
  detailIncident.value = inc
  showDetailModal.value = true
}

async function updateStatus(id, status) {
  try {
    await axios.put(`${API}/incidents/${id}/status`, { status }, {
      headers: { ...headers.value, 'Content-Type': 'application/json' }
    })
    if (status === 'RESOLU' || status === 'REJETE') {
      incidents.value = incidents.value.filter(i => i.id !== id)
    } else {
      const inc = incidents.value.find(i => i.id === id)
      if (inc) inc.status = status
    }
  } catch (e) {
    alert('Erreur: ' + (e.response?.data?.message || e.message))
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
    const res = await axios.get(`${API}/incidents/${inc.id}/comments`, { headers: headers.value })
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
      { headers: { ...headers.value, 'Content-Type': 'application/json' } }
    )
    comments.value.push(res.data.comment)
    newComment.value = ''
  } catch (e) {
    commentError.value = e.response?.data?.message || 'Erreur lors de l\'envoi.'
  } finally {
    submitting.value = false
  }
}

async function deleteComment(id) {
  if (!confirm('Supprimer ce commentaire ?')) return
  try {
    await axios.delete(`${API}/comments/${id}`, { headers: headers.value })
    comments.value = comments.value.filter(c => c.id !== id)
  } catch (e) {
    alert('Erreur lors de la suppression.')
  }
}

function statusLabel(s) {
  const map = { EN_ATTENTE: 'En attente', VALIDE: 'Validé', EN_COURS: 'En cours', RESOLU: 'Résolu', REJETE: 'Rejeté' }
  return map[s] || s
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('fr-FR')
}

function initials(name) {
  return name?.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) || 'AG'
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }
.page h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0 0 1.25rem; }

.error-banner { background: #fee2e2; border: 1px solid #fca5a5; border-radius: 8px; padding: 0.6rem 1rem; font-size: 0.85rem; color: #991b1b; margin-bottom: 1rem; }
.empty { padding: 2rem; text-align: center; color: #94a3b8; }

/* Filters */
.filters-bar { display: flex; flex-direction: column; gap: 10px; margin-bottom: 1.25rem; }
.search-wrap { display: flex; align-items: center; gap: 8px; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; padding: 0 12px; }
.search-input { border: none; outline: none; font-size: 0.85rem; color: #374151; width: 100%; padding: 0.6rem 0; background: transparent; }
.selects-row { display: flex; gap: 10px; flex-wrap: wrap; }
.filter-select { flex: 1; min-width: 140px; padding: 0.55rem 0.875rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.82rem; color: #374151; background: white; outline: none; cursor: pointer; }
.filter-select:focus { border-color: #3b82f6; }

/* Desktop table */
.desktop-table { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.table { width: 100%; border-collapse: collapse; }
.table th { padding: 0.75rem 1rem; text-align: left; font-size: 0.72rem; color: #94a3b8; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; background: #f8fafc; }
.table td { padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; color: #374151; font-size: 0.85rem; }
.table tr:hover td { background: #f8fafc; }

/* Mobile cards */
.mobile-cards { display: none; flex-direction: column; gap: 10px; }
.mobile-card { background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 1rem; cursor: pointer; }
.mobile-card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; margin-bottom: 10px; }
.mobile-card-title { font-size: 0.88rem; font-weight: 600; color: #0f172a; margin: 0 0 3px; }
.mobile-card-meta { font-size: 0.75rem; color: #94a3b8; margin: 0; }
.mobile-actions { margin-top: 4px; }

.badge { padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; white-space: nowrap; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }

.action-btns { display: flex; gap: 6px; flex-wrap: wrap; }
.btn { padding: 5px 12px; background: #3b82f6; color: white; border: none; border-radius: 6px; cursor: pointer; font-size: 0.8rem; font-weight: 500; }
.btn:hover { opacity: 0.85; }
.btn.success { background: #10b981; }
.btn.comment-btn { background: #f1f5f9; color: #374151; }
.btn.comment-btn:hover { background: #e2e8f0; }

/* Modals */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 480px; max-width: 100%; display: flex; flex-direction: column; max-height: 90vh; }
.modal-detail { width: 560px; }
.modal-header { display: flex; align-items: flex-start; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; flex-shrink: 0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.modal-sub { font-size: 0.78rem; color: #94a3b8; margin: 3px 0 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; flex-shrink: 0; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; flex-shrink: 0; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }

.detail-image { width: 100%; max-height: 220px; object-fit: cover; border-radius: 10px; margin-bottom: 0.5rem; }
.detail-grid { display: flex; flex-direction: column; }
.detail-row { display: flex; justify-content: space-between; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid #f1f5f9; gap: 12px; }
.detail-row:last-child { border-bottom: none; }
.detail-label { font-size: 0.72rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; min-width: 90px; padding-top: 2px; }
.detail-value { font-size: 0.85rem; color: #0f172a; text-align: right; }

.comments-list { flex: 1; overflow-y: auto; padding: 1rem 1.5rem; display: flex; flex-direction: column; gap: 12px; min-height: 80px; max-height: 260px; }
.comment-item { display: flex; gap: 10px; }
.comment-avatar { width: 32px; height: 32px; background: #eff6ff; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #1a56db; font-size: 0.7rem; font-weight: 700; flex-shrink: 0; }
.comment-content { flex: 1; }
.comment-header { display: flex; align-items: center; gap: 8px; margin-bottom: 3px; flex-wrap: wrap; }
.comment-author { font-size: 0.82rem; font-weight: 600; color: #0f172a; }
.comment-date { font-size: 0.72rem; color: #94a3b8; }
.comment-text { font-size: 0.83rem; color: #374151; line-height: 1.5; margin: 0 0 4px; }
.btn-delete-comment { background: none; border: none; color: #ef4444; font-size: 0.72rem; cursor: pointer; padding: 0; }
.btn-delete-comment:hover { text-decoration: underline; }

.comment-form { border-top: 1px solid #e2e8f0; padding: 1rem 1.5rem; flex-shrink: 0; }
.comment-input { width: 100%; padding: 0.65rem 0.875rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; font-family: 'Segoe UI', sans-serif; outline: none; resize: vertical; box-sizing: border-box; }
.comment-input:focus { border-color: #0f766e; }
.error-msg { color: #dc2626; font-size: 0.78rem; margin: 6px 0; }
.comment-form-footer { display: flex; align-items: center; justify-content: space-between; margin-top: 8px; }
.comment-hint { font-size: 0.75rem; color: #94a3b8; }
.btn-submit { padding: 0.5rem 1.25rem; background: #0f766e; color: white; border: none; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; }
.btn-submit:disabled { opacity: 0.5; cursor: not-allowed; }

/* Responsive */
@media (max-width: 768px) {
  .page { padding: 1rem; }
  .desktop-table { display: none; }
  .mobile-cards { display: flex; }
}

@media (max-width: 480px) {
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; max-height: 92vh; }
}
</style>
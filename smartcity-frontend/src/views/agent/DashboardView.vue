<template>
  <div class="page">
    <div class="page-header">
      <h1>Bonjour {{ auth.user?.name }} 👋</h1>
      <p class="page-sub">Voici vos interventions assignées</p>
    </div>

    <div class="stats-grid">
      <div class="stat-card" style="border-top: 3px solid #1a56db">
        <p class="stat-label">Total</p>
        <h2 class="stat-value">{{ stats.total }}</h2>
      </div>
      <div class="stat-card" style="border-top: 3px solid #f59e0b">
        <p class="stat-label">En attente</p>
        <h2 class="stat-value">{{ stats.en_attente }}</h2>
      </div>
      <div class="stat-card" style="border-top: 3px solid #3b82f6">
        <p class="stat-label">En cours</p>
        <h2 class="stat-value">{{ stats.en_cours }}</h2>
      </div>
      <div class="stat-card" style="border-top: 3px solid #10b981">
        <p class="stat-label">Résolus</p>
        <h2 class="stat-value">{{ stats.resolus }}</h2>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h3>Dernières interventions</h3>
        <router-link to="/agent/assignments" class="see-all">Voir tout →</router-link>
      </div>

      <div v-if="loading" class="empty">Chargement...</div>
      <div v-else-if="error" class="error-banner">{{ error }}</div>
      <div v-else-if="incidents.length === 0" class="empty">Aucun incident assigné.</div>

      <div v-else>
        <div v-for="inc in incidents.slice(0, 5)" :key="inc.id" class="item" @click="openDetail(inc)">
          <div class="item-left">
            <span :class="['status-dot', inc.status]"></span>
            <div class="item-text">
              <p class="item-title">{{ inc.title }}</p>
              <p class="item-meta">{{ inc.category?.name || '—' }} • {{ formatDate(inc.created_at) }}</p>
            </div>
          </div>
          <div class="item-right">
            <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
            <button v-if="inc.status === 'VALIDE' || inc.status === 'EN_ATTENTE'"
              class="btn-action blue" @click.stop="updateStatus(inc.id, 'EN_COURS')">
              Démarrer
            </button>
            <button v-if="inc.status === 'EN_COURS'"
              class="btn-action green" @click.stop="updateStatus(inc.id, 'RESOLU')">
              Résoudre
            </button>
          </div>
        </div>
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
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const incidents = ref([])
const loading = ref(true)
const error = ref('')

const showDetailModal = ref(false)
const detailIncident = ref(null)

const API = 'http://localhost:8000/api'
const headers = {
  Authorization: `Bearer ${auth.token}`,
  Accept: 'application/json'
}

onMounted(async () => {
  try {
    const { data } = await axios.get(`${API}/my-assignments`, { headers })
    incidents.value = Array.isArray(data) ? data : (data?.data || [])
  } catch (e) {
    error.value = e.response?.data?.message || 'Erreur lors du chargement.'
    console.error(e)
  } finally {
    loading.value = false
  }
})

const stats = computed(() => ({
  total:      incidents.value.length,
  en_attente: incidents.value.filter(i => i.status === 'EN_ATTENTE' || i.status === 'VALIDE').length,
  en_cours:   incidents.value.filter(i => i.status === 'EN_COURS').length,
  resolus:    incidents.value.filter(i => i.status === 'RESOLU').length,
}))

function openDetail(inc) {
  detailIncident.value = inc
  showDetailModal.value = true
}

async function updateStatus(id, status) {
  try {
    await axios.put(`${API}/incidents/${id}/status`, { status }, {
      headers: { ...headers, 'Content-Type': 'application/json' }
    })
    const inc = incidents.value.find(i => i.id === id)
    if (inc) inc.status = status
  } catch (e) {
    alert('Erreur lors de la mise à jour.')
  }
}

function statusLabel(s) {
  const map = { EN_ATTENTE: 'En attente', VALIDE: 'Validé', EN_COURS: 'En cours', RESOLU: 'Résolu', REJETE: 'Rejeté' }
  return map[s] || s
}

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('fr-FR') : '—'
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }
.page-header { margin-bottom: 1.5rem; }
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.85rem; margin: 4px 0 0; }

.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 1.5rem; }
.stat-card { background: white; padding: 1.1rem; border-radius: 12px; border: 1px solid #e2e8f0; text-align: center; }
.stat-label { font-size: 0.78rem; color: #94a3b8; margin: 0 0 8px; }
.stat-value { font-size: 1.6rem; font-weight: 700; color: #0f172a; margin: 0; }

.card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.card-header { display: flex; align-items: center; justify-content: space-between; padding: 1rem 1.25rem; border-bottom: 1px solid #e2e8f0; }
.card-header h3 { font-size: 0.9rem; font-weight: 700; color: #0f172a; margin: 0; }
.see-all { font-size: 0.82rem; color: #0f766e; text-decoration: none; font-weight: 600; white-space: nowrap; }

.empty { padding: 2rem; text-align: center; color: #94a3b8; }
.error-banner { background: #fee2e2; color: #991b1b; padding: 1rem 1.25rem; font-size: 0.85rem; }

.item { display: flex; align-items: center; justify-content: space-between; padding: 0.875rem 1.25rem; border-top: 1px solid #f1f5f9; gap: 12px; transition: background 0.15s; cursor: pointer; }
.item:hover { background: #f8fafc; }
.item-left { display: flex; align-items: center; gap: 12px; flex: 1; min-width: 0; }
.item-text { min-width: 0; }
.item-right { display: flex; align-items: center; gap: 8px; flex-shrink: 0; flex-wrap: wrap; justify-content: flex-end; }

.status-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.status-dot.EN_ATTENTE { background: #f59e0b; }
.status-dot.VALIDE     { background: #8b5cf6; }
.status-dot.EN_COURS   { background: #3b82f6; }
.status-dot.RESOLU     { background: #10b981; }
.status-dot.REJETE     { background: #ef4444; }

.item-title { font-size: 0.85rem; font-weight: 500; color: #0f172a; margin: 0 0 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.item-meta  { font-size: 0.75rem; color: #94a3b8; margin: 0; }

.badge { padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; white-space: nowrap; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }

.btn-action { padding: 4px 10px; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; white-space: nowrap; }
.btn-action.blue  { background: #dbeafe; color: #1e40af; }
.btn-action.green { background: #d1fae5; color: #065f46; }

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

.detail-image { width: 100%; max-height: 220px; object-fit: cover; border-radius: 10px; margin-bottom: 0.5rem; }
.detail-grid { display: flex; flex-direction: column; }
.detail-row { display: flex; justify-content: space-between; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid #f1f5f9; gap: 12px; }
.detail-row:last-child { border-bottom: none; }
.detail-label { font-size: 0.72rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; min-width: 80px; padding-top: 2px; }
.detail-value { font-size: 0.85rem; color: #0f172a; text-align: right; }

/* Responsive */
@media (max-width: 768px) {
  .page { padding: 1rem; }
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .item { flex-direction: column; align-items: flex-start; gap: 8px; }
  .item-right { width: 100%; }
}

@media (max-width: 480px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); gap: 8px; }
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; max-height: 92vh; }
}
</style>
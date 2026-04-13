<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Mes signalements</h1>
        <p class="page-sub">{{ filteredIncidents.length }} signalement(s)</p>
      </div>
      <router-link to="/citoyen/new" class="btn-primary">+ Nouveau</router-link>
    </div>

    <!-- Filtres -->
    <div class="filters-bar">
      <div class="search-wrap">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        <input v-model="search" type="text" placeholder="Rechercher..." class="search-input" />
      </div>
      <select v-model="filterStatus" class="filter-select">
        <option value="">Tous les statuts</option>
        <option value="EN_ATTENTE">En attente</option>
        <option value="VALIDE">Validé</option>
        <option value="EN_COURS">En cours</option>
        <option value="RESOLU">Résolu</option>
        <option value="REJETE">Rejeté</option>
      </select>
    </div>

    <!-- Liste -->
    <div v-if="loading" class="empty-state">Chargement...</div>
    <div v-else-if="filteredIncidents.length === 0" class="empty-state">Aucun signalement trouvé.</div>

    <div v-else class="incidents-list">
      <div v-for="inc in filteredIncidents" :key="inc.id" class="incident-card">
        
        <div class="card-top">
          <div>
            <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
            <span class="incident-id">#{{ inc.id }}</span>
          </div>
          <span class="incident-date">{{ formatDate(inc.created_at) }}</span>
        </div>
        <h4 class="incident-title">{{ inc.title }}</h4>
        <p class="incident-desc">{{ inc.description }}</p>
        <div v-if="inc.image_url" class="incident-image-wrap">
          <img :src="inc.image_url" class="incident-image" alt="photo du signalement" />
        </div>
        <div class="card-footer">
          <span class="tag">{{ inc.category?.name }}</span>
          <div class="card-actions">
            <!-- Citoyen peut modifier seulement si EN_ATTENTE -->
            <button v-if="inc.status === 'EN_ATTENTE'"
              class="btn-edit" @click="openEdit(inc)">
              Modifier
            </button>
            <button v-if="inc.status === 'EN_ATTENTE'"
              class="btn-delete" @click="deleteIncident(inc.id)">
              Supprimer
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal Modifier -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>Modifier le signalement</h3>
          <button class="close-btn" @click="showModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="field">
            <label>Titre</label>
            <input v-model="editForm.title" type="text" />
          </div>
          <div class="field">
            <label>Description</label>
            <textarea v-model="editForm.description" rows="3"></textarea>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showModal = false">Annuler</button>
          <button class="btn-primary" @click="saveEdit">Enregistrer</button>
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
const search = ref('')
const filterStatus = ref('')
const showModal = ref(false)
const editingId = ref(null)
const editForm = ref({ title: '', description: '' })

const API = 'http://localhost:8000/api'
const headers = { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }

onMounted(async () => {
  try {
    const { data } = await axios.get(`${API}/incidents`, { headers })
    incidents.value = data.data || data
  } catch (e) { console.error(e) }
  finally { loading.value = false }
})

const filteredIncidents = computed(() =>
  incidents.value.filter(i => {
    const matchSearch = !search.value || i.title.toLowerCase().includes(search.value.toLowerCase())
    const matchStatus = !filterStatus.value || i.status === filterStatus.value
    return matchSearch && matchStatus
  })
)

function statusLabel(s) {
  const map = { EN_ATTENTE: 'En attente', EN_COURS: 'En cours', RESOLU: 'Résolu', REJETE: 'Rejeté', VALIDE: 'Validé' }
  return map[s] || s
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('fr-FR')
}

function openEdit(inc) {
  editingId.value = inc.id
  editForm.value = { title: inc.title, description: inc.description }
  showModal.value = true
}

async function saveEdit() {
  try {
    await axios.put(`${API}/incidents/${editingId.value}`, editForm.value, {
      headers: { ...headers, 'Content-Type': 'application/json' }
    })
    const idx = incidents.value.findIndex(i => i.id === editingId.value)
    incidents.value[idx] = { ...incidents.value[idx], ...editForm.value }
    showModal.value = false
  } catch (e) { alert('Erreur lors de la modification.') }
}

async function deleteIncident(id) {
  if (!confirm('Supprimer ce signalement ?')) return
  try {
    await axios.delete(`${API}/incidents/${id}`, { headers })
    incidents.value = incidents.value.filter(i => i.id !== id)
  } catch (e) { alert('Erreur lors de la suppression.') }
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.25rem; }
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.82rem; margin: 3px 0 0; }
.btn-primary { padding: 0.55rem 1.25rem; background: #7c3aed; color: white; border: none; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; text-decoration: none; }

.filters-bar { display: flex; gap: 10px; margin-bottom: 1.25rem; }
.search-wrap { display: flex; align-items: center; gap: 8px; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; padding: 0 12px; flex: 1; }
.search-input { border: none; outline: none; font-size: 0.85rem; color: #374151; width: 100%; padding: 0.55rem 0; background: transparent; }
.filter-select { padding: 0.55rem 0.875rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.82rem; color: #374151; background: white; outline: none; }

.empty-state { text-align: center; padding: 3rem; color: #94a3b8; background: white; border-radius: 12px; border: 1px solid #e2e8f0; }

.incidents-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; }
.incident-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1.25rem; }
.card-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.incident-id { color: #94a3b8; font-size: 0.75rem; margin-left: 8px; }
.incident-date { color: #94a3b8; font-size: 0.75rem; }
.incident-title { font-size: 0.9rem; font-weight: 600; color: #0f172a; margin: 0 0 6px; }
.incident-desc { font-size: 0.8rem; color: #94a3b8; margin: 0 0 12px; line-height: 1.4; }
.card-footer { display: flex; align-items: center; justify-content: space-between; border-top: 1px solid #f1f5f9; padding-top: 10px; }
.tag { background: #f1f5f9; color: #475569; padding: 2px 8px; border-radius: 4px; font-size: 0.72rem; }
.card-actions { display: flex; gap: 6px; }

.btn-edit { padding: 4px 12px; background: #eff6ff; color: #1a56db; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; }
.btn-delete { padding: 4px 12px; background: #fee2e2; color: #991b1b; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; }

.badge { padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }

.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal { background: white; border-radius: 16px; width: 500px; max-width: 95vw; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; }
.field { display: flex; flex-direction: column; gap: 5px; }
.field label { font-size: 0.78rem; font-weight: 600; color: #374151; }
.field input, .field textarea { padding: 0.55rem 0.75rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; outline: none; resize: vertical; }
.field input:focus, .field textarea:focus { border-color: #7c3aed; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }

.incident-image-wrap {
  margin-bottom: 10px;
  border-radius: 8px;
  overflow: hidden;
  max-height: 160px;
}
.incident-image {
  width: 100%;
  height: 160px;
  object-fit: cover;
  display: block;
}
</style>
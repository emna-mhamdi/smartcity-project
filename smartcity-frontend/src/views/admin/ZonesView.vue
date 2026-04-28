<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Gestion des zones</h1>
        <p class="page-sub">{{ adminData.zones.length }} zone(s)</p>
      </div>
      <button class="btn-primary" @click="openModal()">+ Nouvelle zone</button>
    </div>

    <div v-if="loading" class="empty-state">Chargement...</div>
    <div v-else-if="adminData.zones.length === 0" class="empty-state">Aucune zone.</div>

    <div v-else class="zones-grid">
      <div v-for="zone in adminData.zones" :key="zone.id" class="zone-card">
        <div class="zone-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a56db" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
        </div>
        <div class="zone-info">
          <p class="zone-name">{{ zone.name }}</p>
          <p class="zone-coords">{{ zone.latitude }}, {{ zone.longitude }}</p>
        </div>
        <div class="zone-actions">
          <button class="btn-edit" @click="openModal(zone)">Modifier</button>
          <button class="btn-delete" @click="deleteZone(zone.id)">✕</button>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ editing ? 'Modifier la zone' : 'Nouvelle zone' }}</h3>
          <button class="close-btn" @click="showModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="field">
            <label>Nom *</label>
            <input v-model="form.name" type="text" placeholder="Ex: Centre-ville" />
          </div>
          <div class="field-row">
            <div class="field">
              <label>Latitude *</label>
              <input v-model="form.latitude" type="number" step="0.0001" placeholder="35.7643" />
            </div>
            <div class="field">
              <label>Longitude *</label>
              <input v-model="form.longitude" type="number" step="0.0001" placeholder="10.8113" />
            </div>
          </div>
          <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showModal = false">Annuler</button>
          <button class="btn-primary" @click="saveZone" :disabled="saving">
            {{ saving ? '...' : (editing ? 'Mettre à jour' : 'Créer') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import { useAdminDataStore } from '@/stores/adminData'

const auth = useAuthStore()
const adminData = useAdminDataStore()

const loading = ref(!adminData.loaded)
const showModal = ref(false)
const editing = ref(null)
const errorMsg = ref('')
const saving = ref(false)
const form = ref({ name: '', latitude: '', longitude: '' })

const API = 'http://localhost:8000/api'
const headers = () => ({ Authorization: `Bearer ${auth.token}`, Accept: 'application/json' })

onMounted(async () => {
  if (!adminData.loaded) {
    await adminData.fetchAll()
  }
  loading.value = false
})

function openModal(zone = null) {
  editing.value = zone
  form.value = zone
    ? { name: zone.name, latitude: zone.latitude, longitude: zone.longitude }
    : { name: '', latitude: '', longitude: '' }
  errorMsg.value = ''
  showModal.value = true
}

async function saveZone() {
  errorMsg.value = ''
  saving.value = true
  try {
    if (editing.value) {
      const { data } = await axios.put(`${API}/zones/${editing.value.id}`, form.value, {
        headers: { ...headers(), 'Content-Type': 'application/json' }
      })
      adminData.updateZone(data.zone)
    } else {
      const { data } = await axios.post(`${API}/zones`, form.value, {
        headers: { ...headers(), 'Content-Type': 'application/json' }
      })
      adminData.addZone(data.zone)
    }
    showModal.value = false
  } catch (e) {
    errorMsg.value = e.response?.data?.message || 'Erreur.'
  } finally {
    saving.value = false
  }
}

async function deleteZone(id) {
  if (!confirm('Supprimer cette zone ?')) return
  try {
    await axios.delete(`${API}/zones/${id}`, { headers: headers() })
    adminData.removeZone(id)
  } catch (e) {
    alert('Erreur lors de la suppression.')
  }
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 10px; }
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.82rem; margin: 3px 0 0; }
.btn-primary { padding: 0.55rem 1.25rem; background: #1a56db; color: white; border: none; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; white-space: nowrap; }
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }

.empty-state { text-align: center; padding: 3rem; color: #94a3b8; background: white; border-radius: 12px; border: 1px solid #e2e8f0; }

.zones-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }
.zone-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1.25rem; display: flex; align-items: center; gap: 12px; }
.zone-icon { width: 40px; height: 40px; background: #eff6ff; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.zone-info { flex: 1; min-width: 0; }
.zone-name { font-size: 0.9rem; font-weight: 600; color: #0f172a; margin: 0 0 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.zone-coords { font-size: 0.75rem; color: #94a3b8; margin: 0; }
.zone-actions { display: flex; gap: 6px; flex-shrink: 0; }
.btn-edit { padding: 4px 10px; background: #eff6ff; color: #1a56db; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; }
.btn-delete { padding: 4px 8px; background: #fee2e2; color: #991b1b; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; }

.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 460px; max-width: 100%; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; }
.field { display: flex; flex-direction: column; gap: 5px; }
.field label { font-size: 0.78rem; font-weight: 600; color: #374151; }
.field input { padding: 0.55rem 0.75rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; outline: none; }
.field input:focus { border-color: #1a56db; }
.field-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.error-msg { background: #fef2f2; border: 1px solid #fecaca; color: #dc2626; padding: 0.6rem; border-radius: 8px; font-size: 0.82rem; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }

@media (max-width: 768px) {
  .page { padding: 1rem; }
  .zones-grid { grid-template-columns: 1fr; }
  .field-row { grid-template-columns: 1fr; }
}
@media (max-width: 480px) {
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; max-height: 90vh; overflow-y: auto; }
}
</style>
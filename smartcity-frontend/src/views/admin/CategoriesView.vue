<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Gestion des catégories</h1>
        <p class="page-sub">{{ adminData.categories.length }} catégorie(s)</p>
      </div>
      <button class="btn-primary" @click="openModal()">+ Nouvelle catégorie</button>
    </div>

    <div v-if="loading" class="empty-state">Chargement...</div>
    <div v-else-if="adminData.categories.length === 0" class="empty-state">Aucune catégorie.</div>

    <div v-else class="categories-grid">
      <div v-for="cat in adminData.categories" :key="cat.id" class="cat-card">
        <div class="cat-color" :style="{ background: cat.color || '#1a56db' }"></div>
        <div class="cat-info">
          <p class="cat-name">{{ cat.name }}</p>
          <p class="cat-count">{{ cat.incidents_count || 0 }} incident(s)</p>
        </div>
        <button class="btn-delete" @click="deleteCategory(cat.id)">✕</button>
      </div>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>Nouvelle catégorie</h3>
          <button class="close-btn" @click="showModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="field">
            <label>Nom *</label>
            <input v-model="form.name" type="text" placeholder="Ex: Route endommagée" />
          </div>
          <div class="field">
            <label>Couleur</label>
            <div class="color-row">
              <input v-model="form.color" type="color" class="color-picker" />
              <span class="color-val">{{ form.color }}</span>
            </div>
          </div>
          <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showModal = false">Annuler</button>
          <button class="btn-primary" @click="saveCategory" :disabled="saving">
            {{ saving ? '...' : 'Créer' }}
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
const errorMsg = ref('')
const saving = ref(false)
const form = ref({ name: '', color: '#1a56db' })

const API = 'http://localhost:8000/api'
const headers = () => ({ Authorization: `Bearer ${auth.token}`, Accept: 'application/json' })

onMounted(async () => {
  if (!adminData.loaded) {
    await adminData.fetchAll()
  }
  loading.value = false
})

function openModal() {
  form.value = { name: '', color: '#1a56db' }
  errorMsg.value = ''
  showModal.value = true
}

async function saveCategory() {
  errorMsg.value = ''
  saving.value = true
  try {
    const { data } = await axios.post(`${API}/categories`, form.value, {
      headers: { ...headers(), 'Content-Type': 'application/json' }
    })
    adminData.addCategory(data.category ?? data)
    showModal.value = false
  } catch (e) {
    errorMsg.value = e.response?.data?.message || 'Erreur.'
  } finally {
    saving.value = false
  }
}

async function deleteCategory(id) {
  if (!confirm('Supprimer cette catégorie ?')) return
  try {
    await axios.delete(`${API}/categories/${id}`, { headers: headers() })
    adminData.removeCategory(id)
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

.categories-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 14px; }
.cat-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1rem 1.25rem; display: flex; align-items: center; gap: 12px; }
.cat-color { width: 12px; height: 40px; border-radius: 4px; flex-shrink: 0; }
.cat-info { flex: 1; min-width: 0; }
.cat-name { font-size: 0.9rem; font-weight: 600; color: #0f172a; margin: 0 0 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cat-count { font-size: 0.75rem; color: #94a3b8; margin: 0; }
.btn-delete { padding: 4px 8px; background: #fee2e2; color: #991b1b; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; flex-shrink: 0; }

.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 420px; max-width: 100%; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; }
.field { display: flex; flex-direction: column; gap: 5px; }
.field label { font-size: 0.78rem; font-weight: 600; color: #374151; }
.field input[type="text"] { padding: 0.55rem 0.75rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; outline: none; }
.field input[type="text"]:focus { border-color: #1a56db; }
.color-row { display: flex; align-items: center; gap: 10px; }
.color-picker { width: 48px; height: 36px; border: 1.5px solid #e2e8f0; border-radius: 8px; padding: 2px; cursor: pointer; }
.color-val { font-size: 0.82rem; color: #64748b; }
.error-msg { background: #fef2f2; border: 1px solid #fecaca; color: #dc2626; padding: 0.6rem; border-radius: 8px; font-size: 0.82rem; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }

@media (max-width: 768px) {
  .page { padding: 1rem; }
  .categories-grid { grid-template-columns: 1fr; }
}
@media (max-width: 480px) {
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; }
}
</style>
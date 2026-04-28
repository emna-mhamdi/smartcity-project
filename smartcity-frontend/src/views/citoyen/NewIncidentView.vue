<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Nouveau signalement</h1>
        <p class="page-sub">Signalez un problème dans votre ville</p>
      </div>
      <router-link to="/citoyen/incidents" class="btn-back">← Retour</router-link>
    </div>

    <div class="form-card">
      <form @submit.prevent="handleSubmit">

        <div class="section-title">Informations générales</div>

        <div class="field">
          <label>Titre du signalement *</label>
          <input v-model="form.title" type="text" placeholder="Ex: Nid de poule Avenue Bourguiba" required />
          <span v-if="errors.title" class="field-error">{{ errors.title }}</span>
        </div>

        <div class="field">
          <label>Description *</label>
          <textarea v-model="form.description" rows="4" placeholder="Décrivez le problème en détail..." required></textarea>
          <span v-if="errors.description" class="field-error">{{ errors.description }}</span>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Catégorie *</label>
            <select v-model="form.category_id" required>
              <option value="">Sélectionner...</option>
              <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
            </select>
            <span v-if="errors.category_id" class="field-error">{{ errors.category_id }}</span>
          </div>
          <div class="field">
            <label>Zone</label>
            <select v-model="form.zone_id">
              <option value="">Sélectionner...</option>
              <option v-for="zone in zones" :key="zone.id" :value="zone.id">{{ zone.name }}</option>
            </select>
          </div>
        </div>

        <div class="section-title">Localisation</div>

        <div class="field">
          <label>Adresse</label>
          <input v-model="form.address" type="text" placeholder="Ex: Avenue Habib Bourguiba, Monastir" />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Latitude</label>
            <input v-model="form.latitude" type="number" step="0.0001" placeholder="35.7643" />
          </div>
          <div class="field">
            <label>Longitude</label>
            <input v-model="form.longitude" type="number" step="0.0001" placeholder="10.8113" />
          </div>
        </div>

        <div class="section-title">Photo</div>

        <div class="field">
          <div class="upload-zone" @click="$refs.fileInput.click()" @dragover.prevent @drop.prevent="handleDrop">
            <div v-if="!imagePreview" class="upload-placeholder">
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="1.5"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17,8 12,3 7,8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
              <p>Cliquez ou glissez une image ici</p>
              <span>JPG, PNG, WEBP — max 5MB</span>
            </div>
            <div v-else class="image-preview-wrap">
              <img :src="imagePreview" class="image-preview" alt="preview" />
              <button type="button" class="remove-image" @click.stop="removeImage">✕ Supprimer</button>
            </div>
          </div>
          <input ref="fileInput" type="file" accept="image/*" style="display:none" @change="handleFileChange" />
        </div>

        <!-- Duplicate warning -->
        <div v-if="duplicateWarning" class="duplicate-notice">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="flex-shrink:0;margin-top:2px"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
          <div>
            <p class="notice-title">Signalement similaire détecté</p>
            <p class="notice-body">{{ duplicateWarning }}</p>
          </div>
        </div>

        <div v-if="successMsg" class="success-msg">{{ successMsg }}</div>
        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>

        <div class="form-actions">
          <router-link to="/citoyen/incidents" class="btn-cancel">Annuler</router-link>
          <button type="submit" class="btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            <span v-else>Envoyer le signalement</span>
          </button>
        </div>

      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const loading = ref(false)
const successMsg = ref('')
const errorMsg = ref('')
const errors = ref({})
const duplicateWarning = ref('')
const categories = ref([])
const zones = ref([])
const fileInput = ref(null)
const imageFile = ref(null)
const imagePreview = ref(null)

const API = 'http://localhost:8000/api'
const headers = { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }

const form = ref({
  title: '',
  description: '',
  category_id: '',
  zone_id: '',
  address: '',
  latitude: '',
  longitude: '',
})

onMounted(async () => {
  try {
    const [catRes, zoneRes] = await Promise.all([
      axios.get(`${API}/categories`, { headers }),
      axios.get(`${API}/zones`, { headers }),
    ])
    categories.value = catRes.data
    zones.value = zoneRes.data
  } catch (e) { console.error(e) }
})

async function handleSubmit() {
  loading.value = true
  errorMsg.value = ''
  successMsg.value = ''
  duplicateWarning.value = ''
  errors.value = {}

  try {
    const formData = new FormData()
    formData.append('title', form.value.title)
    formData.append('description', form.value.description)
    formData.append('category_id', form.value.category_id)
    if (form.value.zone_id)    formData.append('zone_id', form.value.zone_id)
    if (form.value.address)    formData.append('address', form.value.address)
    if (form.value.latitude)   formData.append('latitude', form.value.latitude)
    if (form.value.longitude)  formData.append('longitude', form.value.longitude)
    if (imageFile.value)       formData.append('image', imageFile.value)

    const { data } = await axios.post(`${API}/incidents`, formData, {
      headers: { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }
    })

    if (data.duplicate_info?.is_duplicate) {
      duplicateWarning.value =
        `Votre signalement ressemble à un incident déjà signalé (#${data.duplicate_info.master_incident_id}). ` +
        `Il a été lié automatiquement et recevra les mêmes mises à jour de statut.`
      setTimeout(() => router.push('/citoyen/incidents'), 3500)
    } else {
      successMsg.value = 'Signalement envoyé avec succès !'
      setTimeout(() => router.push('/citoyen/incidents'), 1500)
    }

  } catch (e) {
    if (e.response?.data?.errors) {
      errors.value = e.response.data.errors
    } else {
      errorMsg.value = e.response?.data?.message || "Erreur lors de l'envoi."
    }
  } finally {
    loading.value = false
  }
}

function handleFileChange(e) {
  const file = e.target.files[0]
  if (file) setImageFile(file)
}

function handleDrop(e) {
  const file = e.dataTransfer.files[0]
  if (file && file.type.startsWith('image/')) setImageFile(file)
}

function setImageFile(file) {
  imageFile.value = file
  const reader = new FileReader()
  reader.onload = (e) => { imagePreview.value = e.target.result }
  reader.readAsDataURL(file)
}

function removeImage() {
  imageFile.value = null
  imagePreview.value = null
  if (fileInput.value) fileInput.value.value = ''
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 1.5rem;
  gap: 12px;
  flex-wrap: wrap;
}
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.82rem; margin: 3px 0 0; }
.btn-back { color: #7c3aed; text-decoration: none; font-size: 0.85rem; font-weight: 600; white-space: nowrap; flex-shrink: 0; padding-top: 4px; }

.form-card {
  background: white;
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  padding: 2rem;
  max-width: 700px;
  box-sizing: border-box;
  width: 100%;
}

.section-title {
  font-size: 0.75rem;
  font-weight: 700;
  color: #94a3b8;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin: 1.25rem 0 0.75rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #f1f5f9;
}
.section-title:first-child { margin-top: 0; }

.field { display: flex; flex-direction: column; gap: 6px; margin-bottom: 1rem; }
.field label { font-size: 0.8rem; font-weight: 600; color: #374151; }
.field input, .field select, .field textarea {
  padding: 0.65rem 0.875rem;
  border: 1.5px solid #e2e8f0;
  border-radius: 8px;
  font-size: 0.9rem;
  color: #0f172a;
  outline: none;
  resize: vertical;
  transition: border-color 0.2s;
  font-family: 'Segoe UI', sans-serif;
  box-sizing: border-box;
  width: 100%;
}
.field input:focus, .field select:focus, .field textarea:focus { border-color: #7c3aed; }

.field-row { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.field-error { font-size: 0.75rem; color: #dc2626; }

.duplicate-notice {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  background: #fff7ed;
  border: 1px solid #fed7aa;
  border-radius: 10px;
  padding: 1rem 1.25rem;
  margin-bottom: 1rem;
  color: #92400e;
}
.notice-title { font-size: 0.85rem; font-weight: 700; margin: 0 0 3px; }
.notice-body  { font-size: 0.82rem; margin: 0; line-height: 1.5; }

.success-msg { background: #d1fae5; border: 1px solid #a7f3d0; color: #065f46; padding: 0.75rem 1rem; border-radius: 8px; font-size: 0.85rem; margin-bottom: 1rem; }
.error-msg { background: #fef2f2; border: 1px solid #fecaca; color: #dc2626; padding: 0.75rem 1rem; border-radius: 8px; font-size: 0.85rem; margin-bottom: 1rem; }

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 1.5rem;
  padding-top: 1.25rem;
  border-top: 1px solid #e2e8f0;
  flex-wrap: wrap;
}
.btn-cancel { padding: 0.65rem 1.25rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; color: #374151; text-decoration: none; display: flex; align-items: center; justify-content: center; }
.btn-primary { padding: 0.65rem 1.5rem; background: #7c3aed; color: white; border: none; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; display: flex; align-items: center; gap: 8px; justify-content: center; }
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
.spinner { width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.7s linear infinite; }

.upload-zone { border: 2px dashed #e2e8f0; border-radius: 12px; padding: 1.5rem; cursor: pointer; transition: border-color 0.2s; text-align: center; }
.upload-zone:hover { border-color: #7c3aed; }
.upload-placeholder p { color: #64748b; font-size: 0.875rem; margin: 8px 0 4px; }
.upload-placeholder span { color: #94a3b8; font-size: 0.75rem; }
.image-preview-wrap { position: relative; display: inline-block; max-width: 100%; }
.image-preview { max-height: 200px; max-width: 100%; border-radius: 8px; object-fit: cover; display: block; }
.remove-image { position: absolute; top: 8px; right: 8px; background: rgba(0,0,0,0.6); color: white; border: none; border-radius: 6px; padding: 4px 10px; font-size: 0.75rem; cursor: pointer; }

@keyframes spin { to { transform: rotate(360deg); } }

/* ── Tablet ── */
@media (max-width: 768px) {
  .page { padding: 1rem; }
  .form-card { padding: 1.25rem; }
}

/* ── Mobile ── */
@media (max-width: 480px) {
  .field-row { grid-template-columns: 1fr; gap: 0; }
  .form-actions { flex-direction: column-reverse; }
  .btn-cancel, .btn-primary { width: 100%; box-sizing: border-box; }
  .page-header { flex-direction: column; align-items: flex-start; }
  .upload-zone { padding: 1rem; }
}
</style>
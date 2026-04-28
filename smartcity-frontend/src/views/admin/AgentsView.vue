<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Gestion des agents</h1>
        <p class="page-sub">{{ agents.length }} agent(s)</p>
      </div>
      <button class="btn-primary" @click="openCreate">+ Nouvel agent</button>
    </div>

    <div v-if="loading" class="empty-state">Chargement...</div>
    <div v-else-if="agents.length === 0" class="empty-state">Aucun agent.</div>

    <!-- Desktop table -->
    <div v-else class="table-container desktop-only">
      <table class="table">
        <thead>
          <tr>
            <th>Nom</th>
            <th>Email</th>
            <th class="col-phone">Téléphone</th>
            <th>Incidents assignés</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="agent in agents" :key="agent.id">
            <td>
              <div class="agent-info">
                <div class="avatar">{{ initials(agent.name) }}</div>
                <span class="agent-name">{{ agent.name }}</span>
              </div>
            </td>
            <td class="muted">{{ agent.email }}</td>
            <td class="muted col-phone">{{ agent.phone || '—' }}</td>
            <td><span class="count-badge">{{ agent.assignments_count || 0 }}</span></td>
            <td>
              <div class="action-btns">
                <button class="btn-reset" @click="openReset(agent)">Réinitialiser MDP</button>
                <button class="btn-delete" @click="deleteAgent(agent.id)">Supprimer</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Mobile cards -->
    <div v-if="!loading && agents.length > 0" class="cards-mobile mobile-only">
      <div v-for="agent in agents" :key="agent.id" class="agent-card">
        <div class="card-top">
          <div class="agent-info">
            <div class="avatar">{{ initials(agent.name) }}</div>
            <div>
              <p class="agent-name">{{ agent.name }}</p>
              <p class="muted" style="font-size:0.78rem;margin:0">{{ agent.email }}</p>
            </div>
          </div>
          <span class="count-badge">{{ agent.assignments_count || 0 }} assignés</span>
        </div>
        <div v-if="agent.phone" class="card-phone">📞 {{ agent.phone }}</div>
        <div class="card-actions">
          <button class="btn-reset" @click="openReset(agent)">Réinitialiser MDP</button>
          <button class="btn-delete" @click="deleteAgent(agent.id)">Supprimer</button>
        </div>
      </div>
    </div>

    <!-- Modal Créer agent -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="showCreateModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>Nouvel agent</h3>
          <button class="close-btn" @click="showCreateModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="field-row">
            <div class="field">
              <label>Nom complet *</label>
              <input v-model="createForm.name" type="text" placeholder="Ex: Agent Mohamed" />
            </div>
            <div class="field">
              <label>Téléphone</label>
              <input v-model="createForm.phone" type="text" placeholder="+216 XX XXX XXX" />
            </div>
          </div>
          <div class="field">
            <label>Email *</label>
            <input v-model="createForm.email" type="email" placeholder="agent@smartcity.tn" />
          </div>
          <div class="field-row">
            <div class="field">
              <label>Mot de passe *</label>
              <input v-model="createForm.password" type="password" placeholder="Min. 8 caractères" />
            </div>
            <div class="field">
              <label>Confirmation *</label>
              <input v-model="createForm.password_confirmation" type="password" placeholder="Répéter" />
            </div>
          </div>
          <div v-if="createError" class="error-msg">{{ createError }}</div>
          <div v-if="createSuccess" class="success-msg">{{ createSuccess }}</div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showCreateModal = false">Annuler</button>
          <button class="btn-primary" @click="confirmCreate" :disabled="creating">
            <span v-if="creating">Création...</span>
            <span v-else>Créer l'agent</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Modal reset password -->
    <div v-if="showResetModal" class="modal-overlay" @click.self="showResetModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>Réinitialiser le mot de passe</h3>
          <button class="close-btn" @click="showResetModal = false">✕</button>
        </div>
        <div class="modal-body">
          <p class="modal-info">Agent : <strong>{{ resettingAgent?.name }}</strong></p>
          <div class="field">
            <label>Nouveau mot de passe *</label>
            <input v-model="newPassword" type="password" placeholder="Min. 8 caractères" />
          </div>
          <div class="field">
            <label>Confirmation *</label>
            <input v-model="confirmPassword" type="password" placeholder="Répéter le mot de passe" />
          </div>
          <div v-if="successMsg" class="success-msg">{{ successMsg }}</div>
          <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="showResetModal = false">Annuler</button>
          <button class="btn-primary" @click="confirmReset">Réinitialiser</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const agents = ref([])
const loading = ref(true)

const showResetModal = ref(false)
const resettingAgent = ref(null)
const newPassword = ref('')
const confirmPassword = ref('')
const successMsg = ref('')
const errorMsg = ref('')

const showCreateModal = ref(false)
const creating = ref(false)
const createError = ref('')
const createSuccess = ref('')
const createForm = ref({
  name: '', email: '', phone: '',
  password: '', password_confirmation: ''
})

const API = 'http://localhost:8000/api'
const headers = { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }

onMounted(async () => {
  await loadAgents()
})

async function loadAgents() {
  loading.value = true
  try {
    const { data } = await axios.get(`${API}/users`, { headers })
    agents.value = (data.data || data).filter(u => u.role === 'agent')
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function initials(name) {
  return name?.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) || 'AG'
}

function openCreate() {
  createForm.value = { name: '', email: '', phone: '', password: '', password_confirmation: '' }
  createError.value = ''
  createSuccess.value = ''
  showCreateModal.value = true
}

async function confirmCreate() {
  createError.value = ''
  createSuccess.value = ''
  creating.value = true
  try {
    await axios.post(`${API}/register`, {
      ...createForm.value,
      role: 'agent'
    }, { headers: { ...headers, 'Content-Type': 'application/json' } })
    createSuccess.value = 'Agent créé avec succès !'
    await loadAgents()
    setTimeout(() => { showCreateModal.value = false }, 1200)
  } catch (e) {
    const errors = e.response?.data?.errors
    if (errors) {
      createError.value = Object.values(errors).flat().join(' ')
    } else {
      createError.value = e.response?.data?.message || 'Erreur lors de la création.'
    }
  } finally {
    creating.value = false
  }
}

async function deleteAgent(id) {
  if (!confirm('Supprimer cet agent ?')) return
  try {
    await axios.delete(`${API}/users/${id}`, { headers })
    agents.value = agents.value.filter(a => a.id !== id)
  } catch (e) {
    alert(e.response?.data?.message || 'Erreur lors de la suppression.')
  }
}

function openReset(agent) {
  resettingAgent.value = agent
  newPassword.value = ''
  confirmPassword.value = ''
  successMsg.value = ''
  errorMsg.value = ''
  showResetModal.value = true
}

async function confirmReset() {
  errorMsg.value = ''
  successMsg.value = ''
  if (newPassword.value !== confirmPassword.value) {
    errorMsg.value = 'Les mots de passe ne correspondent pas.'
    return
  }
  try {
    await axios.put(`${API}/reset-password`, {
      user_id: resettingAgent.value.id,
      password: newPassword.value,
      password_confirmation: confirmPassword.value,
    }, { headers: { ...headers, 'Content-Type': 'application/json' } })
    successMsg.value = 'Mot de passe réinitialisé avec succès.'
    setTimeout(() => { showResetModal.value = false }, 1500)
  } catch (e) {
    errorMsg.value = e.response?.data?.message || 'Erreur.'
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

/* Desktop table */
.desktop-only { display: block; }
.mobile-only { display: none; }

.table-container { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.table th { padding: 0.75rem 1rem; text-align: left; font-size: 0.7rem; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; background: #f8fafc; border-bottom: 1px solid #e2e8f0; }
.table td { padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; vertical-align: middle; }
.table tr:hover td { background: #f8fafc; }
.muted { color: #64748b; }

.agent-info { display: flex; align-items: center; gap: 10px; }
.avatar { width: 32px; height: 32px; background: #eff6ff; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #1a56db; font-size: 0.7rem; font-weight: 700; flex-shrink: 0; }
.agent-name { font-weight: 500; color: #0f172a; }
.count-badge { background: #f1f5f9; color: #475569; padding: 2px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; white-space: nowrap; }

.action-btns { display: flex; gap: 6px; flex-wrap: wrap; }
.btn-reset { padding: 4px 10px; background: #fef3c7; color: #92400e; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; white-space: nowrap; }
.btn-delete { padding: 4px 10px; background: #fee2e2; color: #991b1b; border: none; border-radius: 6px; font-size: 0.75rem; cursor: pointer; font-weight: 600; }

/* Mobile cards */
.cards-mobile { display: flex; flex-direction: column; gap: 12px; }
.agent-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1rem 1.25rem; }
.card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; margin-bottom: 10px; }
.card-phone { font-size: 0.78rem; color: #64748b; margin-bottom: 10px; }
.card-actions { display: flex; gap: 8px; }
.card-actions .btn-reset,
.card-actions .btn-delete { flex: 1; text-align: center; padding: 6px 10px; }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.45); display: flex; align-items: center; justify-content: center; z-index: 100; padding: 1rem; }
.modal { background: white; border-radius: 16px; width: 500px; max-width: 100%; max-height: 90vh; display: flex; flex-direction: column; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 1.25rem 1.5rem; border-bottom: 1px solid #e2e8f0; flex-shrink: 0; }
.modal-header h3 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.close-btn { background: none; border: none; font-size: 1rem; color: #94a3b8; cursor: pointer; }
.modal-body { padding: 1.25rem 1.5rem; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; }
.modal-info { font-size: 0.85rem; color: #64748b; margin: 0; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 1rem 1.5rem; border-top: 1px solid #e2e8f0; flex-shrink: 0; }
.field { display: flex; flex-direction: column; gap: 5px; }
.field label { font-size: 0.78rem; font-weight: 600; color: #374151; }
.field input { padding: 0.55rem 0.75rem; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; outline: none; font-family: 'Segoe UI', sans-serif; }
.field input:focus { border-color: #1a56db; }
.field-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.success-msg { background: #d1fae5; border: 1px solid #a7f3d0; color: #065f46; padding: 0.6rem; border-radius: 8px; font-size: 0.82rem; }
.error-msg { background: #fef2f2; border: 1px solid #fecaca; color: #dc2626; padding: 0.6rem; border-radius: 8px; font-size: 0.82rem; }
.btn-cancel { padding: 0.55rem 1rem; background: white; border: 1.5px solid #e2e8f0; border-radius: 8px; font-size: 0.85rem; cursor: pointer; }

@media (max-width: 768px) {
  .page { padding: 1rem; }
  .desktop-only { display: none; }
  .mobile-only { display: flex; }
  .field-row { grid-template-columns: 1fr; }
}

@media (max-width: 480px) {
  .modal-overlay { align-items: flex-end; padding: 0; }
  .modal { border-radius: 16px 16px 0 0; width: 100%; }
}
</style>
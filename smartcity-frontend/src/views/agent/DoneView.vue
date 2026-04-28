<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Interventions terminées</h1>
        <p class="page-sub">{{ incidents.length }} intervention(s) résolue(s)</p>
      </div>
    </div>

    <div v-if="loading" class="empty-state">Chargement...</div>
    <div v-else-if="error" class="error-banner">{{ error }}</div>
    <div v-else-if="incidents.length === 0" class="empty-state">
      <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="1.5" style="margin-bottom:12px"><path d="M22 11.08V12a10 10 0 11-5.93-9.14"/><polyline points="22,4 12,14.01 9,11.01"/></svg>
      <p>Aucune intervention résolue pour l'instant.</p>
    </div>

    <!-- Desktop table -->
    <template v-else>
      <!-- Desktop table -->
      <div class="table-container desktop-table">
        <table class="table">
          <thead>
            <tr>
              <th>Titre</th>
              <th>Catégorie</th>
              <th>Statut</th>
              <th>Assigné le</th>
              <th>Résolu le</th>
              <th>Durée</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="inc in incidents" :key="inc.id">
              <td>
                <p class="inc-title">{{ inc.title }}</p>
                <p class="inc-desc">{{ inc.description }}</p>
              </td>
              <td><span class="tag">{{ inc.category?.name || '—' }}</span></td>
              <td><span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span></td>
              <td class="muted">{{ inc.assigned_at ? formatDate(inc.assigned_at) : '—' }}</td>
              <td class="muted">{{ inc.resolved_at ? formatDate(inc.resolved_at) : '—' }}</td>
              <td>
                <span v-if="inc.assigned_at && inc.resolved_at" class="duration-badge">
                  {{ calcDuration(inc.assigned_at, inc.resolved_at) }}
                </span>
                <span v-else class="muted">—</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Mobile cards -->
      <div class="mobile-cards">
        <div v-for="inc in incidents" :key="inc.id" class="mobile-card">
          <div class="mobile-card-top">
            <div class="mobile-card-main">
              <p class="inc-title">{{ inc.title }}</p>
              <p class="inc-desc">{{ inc.description }}</p>
            </div>
            <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
          </div>
          <div class="mobile-card-meta">
            <span class="tag">{{ inc.category?.name || '—' }}</span>
            <span v-if="inc.assigned_at && inc.resolved_at" class="duration-badge">
              {{ calcDuration(inc.assigned_at, inc.resolved_at) }}
            </span>
          </div>
          <div class="mobile-card-dates">
            <span class="muted">Assigné : {{ inc.assigned_at ? formatDate(inc.assigned_at) : '—' }}</span>
            <span class="muted">Résolu : {{ inc.resolved_at ? formatDate(inc.resolved_at) : '—' }}</span>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const incidents = ref([])
const loading = ref(true)
const error = ref('')

const API = 'http://localhost:8000/api'
const headers = {
  Authorization: `Bearer ${auth.token}`,
  Accept: 'application/json'
}

onMounted(async () => {
  try {
    const { data } = await axios.get(`${API}/my-assignments`, { headers })
    const all = Array.isArray(data) ? data : (data?.data || [])
    incidents.value = all.filter(i => i.status === 'RESOLU' || i.status === 'REJETE')
  } catch (e) {
    error.value = e.response?.data?.message || 'Erreur lors du chargement.'
  } finally {
    loading.value = false
  }
})

function statusLabel(s) {
  const map = { RESOLU: 'Résolu', REJETE: 'Rejeté' }
  return map[s] || s
}

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('fr-FR') : '—'
}

function calcDuration(start, end) {
  if (!start || !end) return '—'
  const diff = new Date(end) - new Date(start)
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  if (days > 0) return `${days}j ${hours}h`
  return `${hours}h`
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }
.page-header { margin-bottom: 1.5rem; }
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.82rem; margin: 3px 0 0; }

.error-banner { background: #fee2e2; border: 1px solid #fca5a5; border-radius: 8px; padding: 0.75rem 1rem; font-size: 0.85rem; color: #991b1b; margin-bottom: 1rem; }

.empty-state {
  text-align: center;
  padding: 3rem;
  color: #94a3b8;
  background: white;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.empty-state p { margin: 0; font-size: 0.9rem; }

/* Desktop table */
.desktop-table { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.table th { padding: 0.75rem 1rem; text-align: left; font-size: 0.7rem; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; background: #f8fafc; }
.table td { padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; vertical-align: middle; }
.table tr:hover td { background: #f8fafc; }

/* Mobile cards */
.mobile-cards { display: none; flex-direction: column; gap: 10px; }
.mobile-card { background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 1rem; display: flex; flex-direction: column; gap: 8px; }
.mobile-card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; }
.mobile-card-main { flex: 1; min-width: 0; }
.mobile-card-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.mobile-card-dates { display: flex; flex-direction: column; gap: 2px; }

.inc-title { font-weight: 500; color: #0f172a; margin: 0 0 2px; font-size: 0.85rem; }
.inc-desc { color: #94a3b8; font-size: 0.75rem; margin: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 100%; }
.muted { color: #64748b; font-size: 0.78rem; }
.tag { background: #f1f5f9; color: #475569; padding: 2px 8px; border-radius: 4px; font-size: 0.72rem; }

.badge { padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; white-space: nowrap; }
.badge.RESOLU { background: #d1fae5; color: #065f46; }
.badge.REJETE { background: #fee2e2; color: #991b1b; }

.duration-badge { background: #eff6ff; color: #1e40af; padding: 2px 8px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; }

/* Responsive */
@media (max-width: 768px) {
  .page { padding: 1rem; }
  .desktop-table { display: none; }
  .mobile-cards { display: flex; }
}
</style>
<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Bonjour, {{ auth.user?.name }} 👋</h1>
        <p class="page-sub">Voici un aperçu de vos signalements</p>
      </div>
      <router-link to="/citoyen/new" class="btn-primary">+ Nouveau signalement</router-link>
    </div>

    <!-- Stats -->
    <div class="stats-grid">
      <div class="stat-card" style="border-top: 3px solid #1a56db">
        <p class="stat-label">Total signalements</p>
        <p class="stat-value">{{ stats.total }}</p>
      </div>
      <div class="stat-card" style="border-top: 3px solid #f59e0b">
        <p class="stat-label">En attente</p>
        <p class="stat-value">{{ stats.en_attente }}</p>
      </div>
      <div class="stat-card" style="border-top: 3px solid #3b82f6">
        <p class="stat-label">En cours</p>
        <p class="stat-value">{{ stats.en_cours }}</p>
      </div>
      <div class="stat-card" style="border-top: 3px solid #10b981">
        <p class="stat-label">Résolus</p>
        <p class="stat-value">{{ stats.resolus }}</p>
      </div>
    </div>

    <!-- Derniers signalements -->
    <div class="card">
      <div class="card-header">
        <h3>Mes derniers signalements</h3>
        <router-link to="/citoyen/incidents" class="see-all">Voir tout →</router-link>
      </div>

      <div v-if="loading" class="empty">Chargement...</div>
      <div v-else-if="incidents.length === 0" class="empty">Aucun signalement pour le moment.</div>

      <div v-else class="incident-list">
        <div v-for="inc in incidents.slice(0, 5)" :key="inc.id" class="incident-item">
          <div class="item-left">
            <span :class="['status-dot', inc.status]"></span>
            <div class="item-text">
              <p class="item-title">{{ inc.title }}</p>
              <p class="item-meta">{{ inc.category?.name }} • {{ formatDate(inc.created_at) }}</p>
            </div>
          </div>
          <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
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

onMounted(async () => {
  try {
    const { data } = await axios.get('http://localhost:8000/api/incidents', {
      headers: { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }
    })
    incidents.value = data.data || data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

const stats = computed(() => ({
  total:      incidents.value.length,
  en_attente: incidents.value.filter(i => i.status === 'EN_ATTENTE').length,
  en_cours:   incidents.value.filter(i => i.status === 'EN_COURS').length,
  resolus:    incidents.value.filter(i => i.status === 'RESOLU').length,
}))

function statusLabel(s) {
  const map = { EN_ATTENTE: 'En attente', EN_COURS: 'En cours', RESOLU: 'Résolu', REJETE: 'Rejeté', VALIDE: 'Validé' }
  return map[s] || s
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('fr-FR')
}
</script>

<style scoped>
.page { padding: 1.5rem 2rem; font-family: 'Segoe UI', sans-serif; }

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
  gap: 1rem;
  flex-wrap: wrap;
}
.page-header h1 { font-size: 1.3rem; font-weight: 700; color: #0f172a; margin: 0; }
.page-sub { color: #94a3b8; font-size: 0.85rem; margin: 4px 0 0; }

.btn-primary {
  padding: 0.55rem 1.25rem;
  background: #7c3aed;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  text-decoration: none;
  white-space: nowrap;
  flex-shrink: 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 1.5rem;
}
.stat-card {
  background: white;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  padding: 1.25rem;
}
.stat-label { font-size: 0.78rem; color: #94a3b8; margin: 0 0 8px; }
.stat-value { font-size: 1.8rem; font-weight: 700; color: #0f172a; margin: 0; }

.card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.25rem;
  border-bottom: 1px solid #e2e8f0;
  gap: 0.5rem;
}
.card-header h3 { font-size: 0.9rem; font-weight: 700; color: #0f172a; margin: 0; }
.see-all { font-size: 0.82rem; color: #7c3aed; text-decoration: none; font-weight: 600; white-space: nowrap; }

.empty { padding: 2rem; text-align: center; color: #94a3b8; font-size: 0.9rem; }

.incident-list { display: flex; flex-direction: column; }
.incident-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.875rem 1.25rem;
  border-top: 1px solid #f1f5f9;
  gap: 0.75rem;
}
.incident-item:first-child { border-top: none; }
.item-left { display: flex; align-items: center; gap: 12px; min-width: 0; flex: 1; }
.item-text { min-width: 0; flex: 1; }

.status-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.status-dot.EN_ATTENTE { background: #f59e0b; }
.status-dot.EN_COURS   { background: #3b82f6; }
.status-dot.RESOLU     { background: #10b981; }
.status-dot.REJETE     { background: #ef4444; }
.status-dot.VALIDE     { background: #8b5cf6; }

.item-title {
  font-size: 0.85rem;
  font-weight: 500;
  color: #0f172a;
  margin: 0 0 3px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.item-meta { font-size: 0.75rem; color: #94a3b8; margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.badge { padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; white-space: nowrap; flex-shrink: 0; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }

/* ── Tablet ── */
@media (max-width: 1024px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
}

/* ── Mobile ── */
@media (max-width: 640px) {
  .page { padding: 1rem; }
  .page-header { flex-direction: column; align-items: flex-start; }
  .btn-primary { width: 100%; text-align: center; box-sizing: border-box; }
  .stats-grid { grid-template-columns: repeat(2, 1fr); gap: 10px; }
  .stat-value { font-size: 1.4rem; }
  .stat-card { padding: 1rem; }
  /* On very small screens, hide badge to save space; show dot color only */
  .incident-item { padding: 0.75rem 1rem; }
}

@media (max-width: 400px) {
  .badge { display: none; }
  .item-meta { white-space: normal; }
}
</style>
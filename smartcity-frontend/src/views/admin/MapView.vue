<template>
  <div class="map-page">
    <!-- Mobile toggle button -->
    <button class="sidebar-toggle" @click="panelOpen = !panelOpen" :class="{ open: panelOpen }">
      <svg v-if="!panelOpen" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/></svg>
      <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      <span>{{ panelOpen ? 'Fermer' : `${filteredIncidents.length} incidents` }}</span>
    </button>

    <!-- Sidebar panel -->
    <div class="map-sidebar" :class="{ open: panelOpen }">
      <div class="sidebar-header">
        <h2>Carte des incidents</h2>
        <p class="sidebar-sub">
          <span v-if="loading">Chargement...</span>
          <span v-else>{{ filteredIncidents.length }} incident(s)</span>
        </p>
      </div>

      <div class="map-filters">
        <div class="search-wrap">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
          <input v-model="search" type="text" placeholder="Rechercher..." class="search-input" />
        </div>
        <div class="filter-chips">
          <button v-for="s in statuses" :key="s.key"
            :class="['chip', { active: activeStatus === s.key }]"
            :style="activeStatus === s.key ? { background: s.color, color: 'white', borderColor: s.color } : {}"
            @click="activeStatus = activeStatus === s.key ? '' : s.key">
            {{ s.label }}
          </button>
        </div>
      </div>

      <div v-if="error" class="error-banner">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12" y2="16"/></svg>
        {{ error }}
        <button class="retry-btn" @click="fetchIncidents">Réessayer</button>
      </div>

      <div v-else-if="loading" class="incident-list">
        <div v-for="n in 5" :key="n" class="skeleton-item">
          <div class="skeleton-dot"></div>
          <div class="skeleton-lines">
            <div class="skeleton-line long"></div>
            <div class="skeleton-line short"></div>
          </div>
        </div>
      </div>

      <div v-else-if="filteredIncidents.length === 0" class="empty-state">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#cbd5e1" stroke-width="1.5"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
        <p>Aucun incident trouvé</p>
      </div>

      <div v-else class="incident-list">
        <div v-for="inc in filteredIncidents" :key="inc.id"
          :class="['incident-item', { active: selectedId === inc.id }]"
          @click="selectIncident(inc)">
          <div class="item-dot" :style="{ background: getStatusColor(inc.status) }"></div>
          <div class="item-content">
            <p class="item-title">{{ inc.title }}</p>
            <div class="item-meta">
              <span class="item-zone">{{ inc.category?.name ?? '—' }}</span>
              <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
            </div>
          </div>
        </div>

        <div v-if="hasMorePages" class="load-more-wrap">
          <button class="load-more-btn" :disabled="loadingMore" @click="loadMore">
            {{ loadingMore ? 'Chargement...' : 'Charger plus' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Map container -->
    <div class="map-container" @click="panelOpen = false">
      <div id="map" ref="mapRef"></div>

      <div class="map-legend">
        <p class="legend-title">Légende</p>
        <div v-for="s in statuses" :key="s.key" class="legend-item">
          <span class="legend-dot" :style="{ background: s.color }"></span>
          <span>{{ s.label }}</span>
        </div>
      </div>

      <div v-if="selectedIncident" class="incident-popup">
        <div class="popup-header">
          <span :class="['badge', selectedIncident.status]">{{ statusLabel(selectedIncident.status) }}</span>
          <button class="close-btn" @click="selectedIncident = null; selectedId = null">✕</button>
        </div>
        <h4 class="popup-title">{{ selectedIncident.title }}</h4>
        <p class="popup-desc">{{ selectedIncident.description }}</p>
        <div class="popup-meta">
          <div class="popup-row">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
            <span>{{ selectedIncident.address ?? `${selectedIncident.latitude}, ${selectedIncident.longitude}` }}</span>
          </div>
          <div class="popup-row">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
            <span>{{ formatDate(selectedIncident.reported_at) }}</span>
          </div>
          <div class="popup-row">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h7"/></svg>
            <span>{{ selectedIncident.category?.name ?? '—' }}</span>
          </div>
          <div class="popup-row">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            <span>{{ selectedIncident.user?.name ?? '—' }}</span>
          </div>
        </div>
        <div class="popup-actions">
          <button class="btn-sm-outline" @click="$router.push('/admin/incidents')">Voir détails</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const mapRef    = ref(null)
const search    = ref('')
const activeStatus = ref('')
const selectedId   = ref(null)
const selectedIncident = ref(null)
const panelOpen = ref(false)

const incidents    = ref([])
const loading      = ref(false)
const loadingMore  = ref(false)
const error        = ref(null)
const currentPage  = ref(1)
const hasMorePages = ref(false)

let mapInstance  = null
let markersLayer = null

const statuses = [
  { key: 'EN_ATTENTE', label: 'En attente', color: '#f59e0b' },
  { key: 'EN_COURS',   label: 'En cours',   color: '#3b82f6' },
  { key: 'VALIDE',     label: 'Validé',     color: '#8b5cf6' },
  { key: 'RESOLU',     label: 'Résolu',     color: '#10b981' },
  { key: 'REJETE',     label: 'Rejeté',     color: '#ef4444' },
]

function statusLabel(s) {
  return statuses.find(st => st.key === s)?.label ?? s
}
function getStatusColor(s) {
  return statuses.find(st => st.key === s)?.color ?? '#94a3b8'
}
function formatDate(dateStr) {
  if (!dateStr) return '—'
  return new Date(dateStr).toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric' })
}

async function fetchIncidents(page = 1) {
  if (page === 1) {
    loading.value = true
    incidents.value = []
  } else {
    loadingMore.value = true
  }
  error.value = null

  try {
    const auth = useAuthStore()
    const headers = { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }
    const params = { page, per_page: 100 }
    if (activeStatus.value) params.status = activeStatus.value

    const res = await axios.get('http://localhost:8000/api/incidents', { headers, params })
    const data = res.data
    const items = data.data ?? data

    if (page === 1) {
      incidents.value = items
    } else {
      incidents.value.push(...items)
    }

    currentPage.value  = data.current_page ?? 1
    hasMorePages.value = (data.current_page ?? 1) < (data.last_page ?? 1)
  } catch (err) {
    error.value = 'Impossible de charger les incidents.'
    console.error(err)
  } finally {
    loading.value     = false
    loadingMore.value = false
  }
}

async function loadMore() {
  await fetchIncidents(currentPage.value + 1)
}

const filteredIncidents = computed(() =>
  incidents.value.filter(i =>
    !search.value || i.title.toLowerCase().includes(search.value.toLowerCase())
  )
)

watch(activeStatus, () => fetchIncidents(1))

function selectIncident(inc) {
  selectedId.value       = inc.id
  selectedIncident.value = inc
  panelOpen.value = false
  if (mapInstance && inc.latitude && inc.longitude) {
    mapInstance.setView([inc.latitude, inc.longitude], 15, { animate: true })
  }
}

function updateMarkers() {
  if (!mapInstance || !markersLayer) return
  markersLayer.clearLayers()

  filteredIncidents.value.forEach(inc => {
    if (!inc.latitude || !inc.longitude) return

    const color = getStatusColor(inc.status)
    const icon  = window.L.divIcon({
      html: `<div style="width:14px;height:14px;background:${color};border-radius:50%;border:2px solid white;box-shadow:0 2px 6px rgba(0,0,0,0.3);cursor:pointer;"></div>`,
      className: '',
      iconSize:   [14, 14],
      iconAnchor: [7, 7],
    })

    const marker = window.L.marker([inc.latitude, inc.longitude], { icon })
    marker.bindTooltip(
      `<strong>${inc.title}</strong><br/><small>${inc.category?.name ?? ''}</small>`,
      { className: 'custom-tooltip' }
    )
    marker.on('click', () => selectIncident(inc))
    markersLayer.addLayer(marker)
  })
}

watch(filteredIncidents, () => updateMarkers())

function initMap() {
  const script  = document.createElement('script')
  script.src    = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'
  script.onload = () => {
    const link  = document.createElement('link')
    link.rel    = 'stylesheet'
    link.href   = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'
    document.head.appendChild(link)

    setTimeout(() => {
      mapInstance = window.L.map('map', { zoomControl: false })
        .setView([35.7643, 10.8113], 12)

      window.L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        attribution: '© OpenStreetMap © Carto',
        maxZoom: 19,
      }).addTo(mapInstance)

      window.L.control.zoom({ position: 'bottomright' }).addTo(mapInstance)
      markersLayer = window.L.layerGroup().addTo(mapInstance)
      updateMarkers()
    }, 100)
  }
  document.head.appendChild(script)
}

onMounted(async () => {
  await fetchIncidents()
  initMap()
})
</script>

<style scoped>
.map-page { display: flex; height: 100vh; font-family: 'DM Sans', sans-serif; overflow: hidden; position: relative; }

/* Mobile toggle button */
.sidebar-toggle {
  display: none;
  position: fixed;
  top: 66px;
  left: 12px;
  z-index: 200;
  background: #0f172a;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 8px 14px;
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
  align-items: center;
  gap: 6px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.3);
}

.map-sidebar {
  width: 320px;
  background: white;
  border-right: 1px solid #e2e8f0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  flex-shrink: 0;
  z-index: 100;
}

.sidebar-header { padding: 1.25rem 1.25rem 0.75rem; border-bottom: 1px solid #e2e8f0; }
.sidebar-header h2 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.sidebar-sub { color: #94a3b8; font-size: 0.78rem; margin: 3px 0 0; }

.map-filters { padding: 0.75rem 1rem; border-bottom: 1px solid #e2e8f0; display: flex; flex-direction: column; gap: 8px; }
.search-wrap { display: flex; align-items: center; gap: 8px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 0 10px; }
.search-input { border: none; outline: none; font-size: 0.82rem; color: #374151; width: 100%; padding: 0.5rem 0; background: transparent; }
.filter-chips { display: flex; gap: 6px; flex-wrap: wrap; }
.chip { padding: 3px 10px; border: 1px solid #e2e8f0; border-radius: 20px; font-size: 0.72rem; cursor: pointer; color: #64748b; background: white; transition: all 0.15s; }
.chip:hover { border-color: #94a3b8; }

.error-banner { margin: 0.75rem 1rem; padding: 0.65rem 0.85rem; background: #fef2f2; border: 1px solid #fecaca; border-radius: 8px; font-size: 0.78rem; color: #b91c1c; display: flex; align-items: center; gap: 6px; }
.retry-btn { margin-left: auto; font-size: 0.72rem; color: #1a56db; background: none; border: none; cursor: pointer; text-decoration: underline; }

.skeleton-item { display: flex; align-items: flex-start; gap: 10px; padding: 0.75rem 1rem; }
.skeleton-dot { width: 8px; height: 8px; border-radius: 50%; background: #e2e8f0; flex-shrink: 0; margin-top: 5px; }
.skeleton-lines { flex: 1; display: flex; flex-direction: column; gap: 6px; }
.skeleton-line { height: 10px; border-radius: 4px; background: #e2e8f0; animation: pulse 1.4s ease-in-out infinite; }
.skeleton-line.long { width: 80%; }
.skeleton-line.short { width: 50%; }
@keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.4; } }

.empty-state { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; color: #94a3b8; font-size: 0.82rem; padding: 2rem; }

.incident-list { flex: 1; overflow-y: auto; padding: 0.5rem 0; }
.incident-item { display: flex; align-items: flex-start; gap: 10px; padding: 0.75rem 1rem; cursor: pointer; transition: background 0.1s; border-left: 3px solid transparent; }
.incident-item:hover { background: #f8fafc; }
.incident-item.active { background: #eff6ff; border-left-color: #1a56db; }
.item-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; margin-top: 5px; }
.item-content { flex: 1; min-width: 0; }
.item-title { font-size: 0.82rem; font-weight: 500; color: #0f172a; margin: 0 0 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.item-meta { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
.item-zone { font-size: 0.72rem; color: #94a3b8; }

.load-more-wrap { padding: 0.75rem 1rem; text-align: center; }
.load-more-btn { padding: 0.4rem 1.2rem; border: 1px solid #e2e8f0; border-radius: 20px; font-size: 0.78rem; cursor: pointer; color: #64748b; background: white; }
.load-more-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.badge { padding: 2px 7px; border-radius: 20px; font-size: 0.68rem; font-weight: 600; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }

.map-container { flex: 1; position: relative; }
#map { width: 100%; height: 100%; }

.map-legend { position: absolute; top: 16px; right: 16px; background: white; border-radius: 10px; padding: 0.75rem 1rem; border: 1px solid #e2e8f0; z-index: 1000; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }
.legend-title { font-size: 0.72rem; font-weight: 700; color: #374151; margin: 0 0 8px; text-transform: uppercase; letter-spacing: 0.5px; }
.legend-item { display: flex; align-items: center; gap: 7px; font-size: 0.75rem; color: #64748b; margin-bottom: 4px; }
.legend-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

.incident-popup { position: absolute; bottom: 24px; left: 16px; width: 280px; background: white; border-radius: 12px; border: 1px solid #e2e8f0; z-index: 1000; box-shadow: 0 4px 20px rgba(0,0,0,0.12); overflow: hidden; }
.popup-header { display: flex; align-items: center; justify-content: space-between; padding: 0.75rem 1rem 0; }
.popup-title { font-size: 0.88rem; font-weight: 600; color: #0f172a; margin: 6px 1rem 4px; }
.popup-desc { font-size: 0.78rem; color: #94a3b8; margin: 0 1rem 8px; line-height: 1.4; }
.popup-meta { padding: 0 1rem 8px; display: flex; flex-direction: column; gap: 4px; }
.popup-row { display: flex; align-items: center; gap: 7px; font-size: 0.75rem; color: #64748b; }
.popup-actions { display: flex; gap: 8px; padding: 0.75rem 1rem; border-top: 1px solid #f1f5f9; }
.close-btn { background: none; border: none; color: #94a3b8; cursor: pointer; font-size: 0.9rem; }
.btn-sm-outline { flex: 1; padding: 0.45rem; border: 1.5px solid #e2e8f0; border-radius: 7px; font-size: 0.78rem; cursor: pointer; color: #374151; background: white; }

/* Responsive */
@media (max-width: 768px) {
  .sidebar-toggle { display: flex; }

  .map-sidebar {
    position: fixed;
    top: 54px;
    left: 0;
    height: calc(100vh - 54px);
    width: 100%;
    max-width: 360px;
    transform: translateX(-100%);
    transition: transform 0.25s ease;
    border-right: none;
    box-shadow: 4px 0 20px rgba(0,0,0,0.15);
  }
  .map-sidebar.open {
    transform: translateX(0);
  }

  .map-container { width: 100%; }

  .map-legend { display: none; }

  .incident-popup {
    left: 8px;
    right: 8px;
    width: auto;
    bottom: 16px;
  }
}
</style>
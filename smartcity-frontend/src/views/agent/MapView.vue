<template>
  <div class="map-page">

    <!-- Sidebar -->
    <div class="map-sidebar">
      <div class="sidebar-header">
        <h2>Incidents assignés</h2>
        <p class="sidebar-sub">{{ filteredIncidents.length }} incident(s)</p>
      </div>

      <!-- Filtres -->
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

      <!-- Liste incidents -->
      <div v-if="loading" class="empty">Chargement...</div>
      <div v-else-if="error" class="error-banner">{{ error }}</div>
      <div v-else class="incident-list">
        <div v-for="inc in filteredIncidents" :key="inc.id"
          :class="['incident-item', { active: selectedId === inc.id }]"
          @click="selectIncident(inc)">
          <div class="item-dot" :style="{ background: getStatusColor(inc.status) }"></div>
          <div class="item-content">
            <p class="item-title">{{ inc.title }}</p>
            <div class="item-meta">
              <span class="item-cat">{{ inc.category?.name || '—' }}</span>
              <span :class="['badge', inc.status]">{{ statusLabel(inc.status) }}</span>
            </div>
          </div>
        </div>
        <div v-if="filteredIncidents.length === 0" class="empty">Aucun incident trouvé.</div>
      </div>
    </div>

    <!-- Map -->
    <div class="map-container">
      <div id="map" ref="mapRef"></div>

      <!-- Légende -->
      <div class="map-legend">
        <p class="legend-title">Légende</p>
        <div v-for="s in statuses" :key="s.key" class="legend-item">
          <span class="legend-dot" :style="{ background: s.color }"></span>
          <span>{{ s.label }}</span>
        </div>
      </div>

      <!-- Popup incident sélectionné -->
      <div v-if="selectedIncident" class="incident-popup">
        <div class="popup-header">
          <span :class="['badge', selectedIncident.status]">{{ statusLabel(selectedIncident.status) }}</span>
          <button class="close-btn" @click="selectedIncident = null">✕</button>
        </div>
        <h4 class="popup-title">{{ selectedIncident.title }}</h4>
        <p class="popup-desc">{{ selectedIncident.description }}</p>
        <div class="popup-meta">
          <div class="popup-row">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h7"/></svg>
            <span>{{ selectedIncident.category?.name || '—' }}</span>
          </div>
          <div class="popup-row" v-if="selectedIncident.zone">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
            <span>{{ selectedIncident.zone?.name || '—' }}</span>
          </div>
          <div class="popup-row">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
            <span>{{ formatDate(selectedIncident.created_at) }}</span>
          </div>
          <div class="popup-row" v-if="selectedIncident.assigned_at">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>
            <span>Assigné le {{ formatDate(selectedIncident.assigned_at) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const mapRef = ref(null)
const search = ref('')
const activeStatus = ref('')
const selectedId = ref(null)
const selectedIncident = ref(null)
const incidents = ref([])
const loading = ref(true)
const error = ref('')
let mapInstance = null
let markersLayer = null

const API = 'http://localhost:8000/api'
const headers = { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }

const statuses = [
  { key: 'EN_ATTENTE', label: 'En attente', color: '#f59e0b' },
  { key: 'VALIDE',     label: 'Validé',     color: '#8b5cf6' },
  { key: 'EN_COURS',   label: 'En cours',   color: '#3b82f6' },
  { key: 'RESOLU',     label: 'Résolu',     color: '#10b981' },
  { key: 'REJETE',     label: 'Rejeté',     color: '#ef4444' },
]

// Charger les incidents selon le rôle
onMounted(async () => {
  try {
    let data = []
    if (auth.user?.role === 'agent') {
      // Agent : seulement ses assignments
      const res = await axios.get(`${API}/my-assignments`, { headers })
      data = Array.isArray(res.data) ? res.data : (res.data?.data || [])
    } else {
      // Admin : tous les incidents
      const res = await axios.get(`${API}/incidents`, { headers })
      data = res.data.data || res.data
    }
    // Garder seulement ceux avec coordonnées
    incidents.value = data.filter(i => i.latitude && i.longitude)
  } catch (e) {
    error.value = e.response?.data?.message || 'Erreur lors du chargement.'
    console.error(e)
  } finally {
    loading.value = false
  }

  // Initialiser Leaflet
  const script = document.createElement('script')
  script.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'
  script.onload = () => {
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'
    document.head.appendChild(link)

    setTimeout(() => {
      mapInstance = window.L.map('map', { zoomControl: false })
        .setView([35.7643, 10.8113], 13)

      window.L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        attribution: '© OpenStreetMap © Carto',
        maxZoom: 19,
      }).addTo(mapInstance)

      window.L.control.zoom({ position: 'bottomright' }).addTo(mapInstance)
      markersLayer = window.L.layerGroup().addTo(mapInstance)
      updateMarkers()
    }, 150)
  }
  document.head.appendChild(script)
})

// Filtres
const filteredIncidents = computed(() =>
  incidents.value.filter(i => {
    const matchSearch = !search.value ||
      i.title?.toLowerCase().includes(search.value.toLowerCase()) ||
      i.category?.name?.toLowerCase().includes(search.value.toLowerCase())
    const matchStatus = !activeStatus.value || i.status === activeStatus.value
    return matchSearch && matchStatus
  })
)

function getStatusColor(s) {
  return statuses.find(st => st.key === s)?.color || '#94a3b8'
}

function statusLabel(s) {
  const map = { EN_ATTENTE: 'En attente', VALIDE: 'Validé', EN_COURS: 'En cours', RESOLU: 'Résolu', REJETE: 'Rejeté' }
  return map[s] || s
}

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('fr-FR') : '—'
}

function selectIncident(inc) {
  selectedId.value = inc.id
  selectedIncident.value = inc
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
    const isSelected = selectedId.value === inc.id

    const icon = window.L.divIcon({
      html: `<div style="
        width: ${isSelected ? 18 : 14}px;
        height: ${isSelected ? 18 : 14}px;
        background: ${color};
        border-radius: 50%;
        border: ${isSelected ? '3px' : '2px'} solid white;
        box-shadow: 0 2px 6px rgba(0,0,0,0.3);
        cursor: pointer;
        transition: all 0.2s;
      "></div>`,
      className: '',
      iconSize: [isSelected ? 18 : 14, isSelected ? 18 : 14],
      iconAnchor: [isSelected ? 9 : 7, isSelected ? 9 : 7],
    })

    const marker = window.L.marker([inc.latitude, inc.longitude], { icon })
    marker.bindTooltip(`
      <strong>${inc.title}</strong><br/>
      <small>${statusLabel(inc.status)}</small>
    `, { className: 'custom-tooltip' })
    marker.on('click', () => selectIncident(inc))
    markersLayer.addLayer(marker)
  })
}

// Recharger markers quand filtre change
watch(filteredIncidents, () => updateMarkers())
watch(selectedId, () => updateMarkers())
</script>

<style scoped>
.map-page { display: flex; height: 100vh; font-family: 'Segoe UI', sans-serif; overflow: hidden; }

/* Sidebar */
.map-sidebar { width: 300px; background: white; border-right: 1px solid #e2e8f0; display: flex; flex-direction: column; overflow: hidden; flex-shrink: 0; }
.sidebar-header { padding: 1.25rem 1.25rem 0.75rem; border-bottom: 1px solid #e2e8f0; }
.sidebar-header h2 { font-size: 1rem; font-weight: 700; color: #0f172a; margin: 0; }
.sidebar-sub { color: #94a3b8; font-size: 0.78rem; margin: 3px 0 0; }

.map-filters { padding: 0.75rem 1rem; border-bottom: 1px solid #e2e8f0; display: flex; flex-direction: column; gap: 8px; }
.search-wrap { display: flex; align-items: center; gap: 8px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 0 10px; }
.search-input { border: none; outline: none; font-size: 0.82rem; color: #374151; width: 100%; padding: 0.5rem 0; background: transparent; }

.filter-chips { display: flex; gap: 5px; flex-wrap: wrap; }
.chip { padding: 3px 8px; border: 1px solid #e2e8f0; border-radius: 20px; font-size: 0.7rem; cursor: pointer; color: #64748b; background: white; transition: all 0.15s; }
.chip:hover { border-color: #94a3b8; }

.incident-list { flex: 1; overflow-y: auto; padding: 0.5rem 0; }
.incident-item { display: flex; align-items: flex-start; gap: 10px; padding: 0.75rem 1rem; cursor: pointer; border-left: 3px solid transparent; transition: background 0.1s; }
.incident-item:hover { background: #f8fafc; }
.incident-item.active { background: #eff6ff; border-left-color: #1a56db; }

.item-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; margin-top: 4px; }
.item-content { flex: 1; min-width: 0; }
.item-title { font-size: 0.82rem; font-weight: 500; color: #0f172a; margin: 0 0 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.item-meta { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
.item-cat { font-size: 0.72rem; color: #94a3b8; }

.empty { padding: 2rem; text-align: center; color: #94a3b8; font-size: 0.85rem; }
.error-banner { background: #fee2e2; color: #991b1b; padding: 0.75rem 1rem; font-size: 0.82rem; margin: 0.5rem; border-radius: 8px; }

.badge { padding: 2px 7px; border-radius: 20px; font-size: 0.68rem; font-weight: 600; }
.badge.EN_ATTENTE { background: #fef3c7; color: #92400e; }
.badge.VALIDE     { background: #e0e7ff; color: #3730a3; }
.badge.EN_COURS   { background: #dbeafe; color: #1e40af; }
.badge.RESOLU     { background: #d1fae5; color: #065f46; }
.badge.REJETE     { background: #fee2e2; color: #991b1b; }

/* Map */
.map-container { flex: 1; position: relative; }
#map { width: 100%; height: 100%; }

.map-legend { position: absolute; top: 16px; right: 16px; background: white; border-radius: 10px; padding: 0.75rem 1rem; border: 1px solid #e2e8f0; z-index: 1000; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }
.legend-title { font-size: 0.72rem; font-weight: 700; color: #374151; margin: 0 0 8px; text-transform: uppercase; letter-spacing: 0.5px; }
.legend-item { display: flex; align-items: center; gap: 7px; font-size: 0.75rem; color: #64748b; margin-bottom: 4px; }
.legend-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

.incident-popup { position: absolute; bottom: 24px; left: 16px; width: 270px; background: white; border-radius: 12px; border: 1px solid #e2e8f0; z-index: 1000; box-shadow: 0 4px 20px rgba(0,0,0,0.12); overflow: hidden; }
.popup-header { display: flex; align-items: center; justify-content: space-between; padding: 0.75rem 1rem 0; }
.popup-title { font-size: 0.88rem; font-weight: 600; color: #0f172a; margin: 6px 1rem 4px; }
.popup-desc { font-size: 0.78rem; color: #94a3b8; margin: 0 1rem 8px; line-height: 1.4; max-height: 40px; overflow: hidden; }
.popup-meta { padding: 0 1rem 0.75rem; display: flex; flex-direction: column; gap: 4px; }
.popup-row { display: flex; align-items: center; gap: 7px; font-size: 0.75rem; color: #64748b; }
.close-btn { background: none; border: none; color: #94a3b8; cursor: pointer; font-size: 0.9rem; }

@media (max-width: 768px) {
  .map-page { flex-direction: column; }
  .map-sidebar { width: 100%; height: 200px; }
}
</style>
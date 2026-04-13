import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

export const useAdminDataStore = defineStore('adminData', () => {
  const zones = ref([])
  const categories = ref([])
  const loaded = ref(false)

  async function fetchAll() {
    const auth = useAuthStore()
    const headers = { Authorization: `Bearer ${auth.token}`, Accept: 'application/json' }
    try {
      const [zRes, cRes] = await Promise.all([
        axios.get('http://localhost:8000/api/zones', { headers }),
        axios.get('http://localhost:8000/api/categories', { headers }),
      ])
      zones.value = zRes.data
      categories.value = cRes.data
      loaded.value = true
    } catch (e) {
      console.error(e)
    }
  }

  function addZone(zone) { zones.value.push(zone) }
  function updateZone(updated) {
    const idx = zones.value.findIndex(z => z.id === updated.id)
    if (idx !== -1) zones.value[idx] = updated
  }
  function removeZone(id) { zones.value = zones.value.filter(z => z.id !== id) }

  function addCategory(cat) { categories.value.push(cat) }
  function removeCategory(id) { categories.value = categories.value.filter(c => c.id !== id) }

  return { zones, categories, loaded, fetchAll, addZone, updateZone, removeZone, addCategory, removeCategory }
})
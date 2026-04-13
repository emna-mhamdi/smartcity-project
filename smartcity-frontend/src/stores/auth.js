import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const token = ref(localStorage.getItem('token') || null)

  axios.defaults.headers.common['Accept'] = 'application/json'
 
  if (token.value) axios.defaults.headers.common['Authorization'] = `Bearer ${token.value}`

  async function login(credentials) {
    const { data } = await axios.post(`${API}/login`, credentials)
    const t = data.token || data.access_token
    token.value = t
    user.value = data.user
    localStorage.setItem('token', t)
    localStorage.setItem('user', JSON.stringify(data.user))
    axios.defaults.headers.common['Authorization'] = `Bearer ${t}`
    return data
  }

  async function register(payload) {
    const { data } = await axios.post(`${API}/register`, payload)
    const t = data.token || data.access_token
    token.value = t
    user.value = data.user
    localStorage.setItem('token', t)
    localStorage.setItem('user', JSON.stringify(data.user))
    axios.defaults.headers.common['Authorization'] = `Bearer ${t}`
    return data
  }

  async function logout() {
    try { await axios.post(`${API}/logout`) } catch {}
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    delete axios.defaults.headers.common['Authorization']
  }

  function isAdmin() { return user.value?.role === 'admin' }
  function isAgent() { return user.value?.role === 'agent' }
  function isCitoyen() { return user.value?.role === 'citoyen' }

  return { user, token, login, register, logout, isAdmin, isAgent, isCitoyen }
})

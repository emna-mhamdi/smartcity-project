<template>
  <div class="auth-page">
    <div class="auth-left">
      <div class="brand">
        <div class="brand-icon">
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
            <circle cx="16" cy="16" r="16" fill="#1a56db"/>
            <path d="M8 20l4-8 4 6 3-4 5 6H8z" fill="white" opacity="0.9"/>
            <circle cx="22" cy="10" r="3" fill="white" opacity="0.7"/>
          </svg>
        </div>
        <span class="brand-name">SmartCity</span>
      </div>
      <div class="hero-text">
        <h1>Gestion intelligente<br/>des incidents urbains</h1>
        <p>Plateforme centralisée pour signaler, suivre et résoudre les incidents de votre ville en temps réel.</p>
      </div>
      <div class="stats-row">
        <div class="stat">
          <span class="stat-num">2.4k</span>
          <span class="stat-label">Incidents résolus</span>
        </div>
        <div class="stat">
          <span class="stat-num">98%</span>
          <span class="stat-label">Taux de satisfaction</span>
        </div>
        <div class="stat">
          <span class="stat-num">48h</span>
          <span class="stat-label">Délai moyen</span>
        </div>
      </div>
    </div>

    <div class="auth-right">
      <div class="auth-card">

        <!-- Tabs: only show on login/register -->
        <div v-if="mode === 'login' || mode === 'register'" class="tabs">
          <button :class="['tab', { active: mode === 'login' }]" @click="mode = 'login'">Connexion</button>
          <button :class="['tab', { active: mode === 'register' }]" @click="mode = 'register'">Inscription</button>
        </div>

        <!-- Login -->
        <form v-if="mode === 'login'" @submit.prevent="handleLogin" class="form">
          <h2>Bon retour</h2>
          <p class="form-sub">Connectez-vous à votre espace</p>

          <div class="field">
            <label>Email</label>
            <input v-model="loginForm.email" type="email" placeholder="vous@exemple.com" required />
          </div>
          <div class="field">
            <label>Mot de passe</label>
            <div class="input-wrap">
              <input v-model="loginForm.password" :type="showPass ? 'text' : 'password'" placeholder="••••••••" required />
              <button type="button" class="eye-btn" @click="showPass = !showPass">
                <svg v-if="!showPass" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19m-6.72-1.07a3 3 0 11-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>
              </button>
            </div>
            <div class="forgot-link">
              <a @click.prevent="mode = 'forgot'" href="#">Mot de passe oublié ?</a>
            </div>
          </div>

          <div v-if="error" class="error-msg">{{ error }}</div>

          <button type="submit" class="btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            <span v-else>Se connecter</span>
          </button>
        </form>

        <!-- Register -->
        <form v-if="mode === 'register'" @submit.prevent="handleRegister" class="form">
          <h2>Créer un compte</h2>
          <p class="form-sub">Rejoignez la plateforme SmartCity</p>

          <div class="field-row">
            <div class="field">
              <label>Nom complet</label>
              <input v-model="registerForm.name" type="text" placeholder="Emna Mhamdi" required />
            </div>
            <div class="field">
              <label>Téléphone</label>
              <input v-model="registerForm.phone" type="text" placeholder="+216 XX XXX XXX" />
            </div>
          </div>
          <div class="field">
            <label>Email</label>
            <input v-model="registerForm.email" type="email" placeholder="vous@exemple.com" required />
          </div>
          <div class="field-row">
            <div class="field">
              <label>Mot de passe</label>
              <input v-model="registerForm.password" type="password" placeholder="••••••••" required />
            </div>
            <div class="field">
              <label>Confirmation</label>
              <input v-model="registerForm.password_confirmation" type="password" placeholder="••••••••" required />
            </div>
          </div>

          <div v-if="error" class="error-msg">{{ error }}</div>

          <button type="submit" class="btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            <span v-else>Créer mon compte</span>
          </button>
        </form>

        <!-- Forgot Password -->
        <form v-if="mode === 'forgot'" @submit.prevent="handleForgot" class="form">
          <h2>Mot de passe oublié</h2>
          <p class="form-sub">Entrez votre email pour recevoir un lien de réinitialisation</p>

          <div class="field">
            <label>Email</label>
            <input v-model="forgotEmail" type="email" placeholder="vous@exemple.com" required />
          </div>

          <div v-if="forgotSuccess" class="success-msg">{{ forgotSuccess }}</div>
          <div v-if="error" class="error-msg">{{ error }}</div>

          <button type="submit" class="btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            <span v-else>Envoyer le lien</span>
          </button>

          <button type="button" class="btn-back" @click="mode = 'login'">← Retour à la connexion</button>
        </form>

        <!-- Reset Password -->
        <form v-if="mode === 'reset'" @submit.prevent="handleReset" class="form">
          <h2>Nouveau mot de passe</h2>
          <p class="form-sub">Choisissez votre nouveau mot de passe</p>

          <!-- Token & email are hidden — auto-filled from URL params -->
          <div v-if="!resetForm.token" class="error-msg">
            ⚠️ Lien invalide. Veuillez redemander un email de réinitialisation.
          </div>

          <div class="field">
            <label>Nouveau mot de passe</label>
            <div class="input-wrap">
              <input v-model="resetForm.password" :type="showNewPass ? 'text' : 'password'" placeholder="••••••••" required />
              <button type="button" class="eye-btn" @click="showNewPass = !showNewPass">
                <svg v-if="!showNewPass" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19m-6.72-1.07a3 3 0 11-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>
              </button>
            </div>
          </div>
          <div class="field">
            <label>Confirmation</label>
            <input v-model="resetForm.password_confirmation" type="password" placeholder="••••••••" required />
          </div>

          <div v-if="resetSuccess" class="success-msg">{{ resetSuccess }}</div>
          <div v-if="error" class="error-msg">{{ error }}</div>

          <button type="submit" class="btn-primary" :disabled="loading || !resetForm.token">
            <span v-if="loading" class="spinner"></span>
            <span v-else>Réinitialiser le mot de passe</span>
          </button>

          <button type="button" class="btn-back" @click="mode = 'login'">← Retour à la connexion</button>
        </form>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import axios from 'axios'

const API = 'http://localhost:8000/api'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const mode = ref('login')
const showPass = ref(false)
const showNewPass = ref(false)
const loading = ref(false)
const error = ref('')

const loginForm = ref({ email: '', password: '' })
const registerForm = ref({ name: '', email: '', phone: '', password: '', password_confirmation: '' })

const forgotEmail = ref('')
const forgotSuccess = ref('')
const resetSuccess = ref('')
const resetForm = ref({
  email: '',
  token: '',
  password: '',
  password_confirmation: ''
})

// ✅ On mount: check URL for ?mode=reset&token=...&email=...
// This handles the click from the email reset link
onMounted(() => {
  if (route.query.mode === 'reset') {
    resetForm.value.token = route.query.token || ''
    resetForm.value.email = route.query.email || ''
    mode.value = 'reset'
  }
})

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(loginForm.value)
    const role = auth.user?.role
    if (role === 'admin') router.push('/admin/dashboard')
    else if (role === 'agent') router.push('/agent/dashboard')
    else router.push('/citoyen/dashboard')
  } catch (e) {
    error.value = e.response?.data?.message || e.message || 'Identifiants incorrects.'
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  error.value = ''
  loading.value = true
  try {
    await auth.register(registerForm.value)
    router.push('/citoyen/dashboard')
  } catch (e) {
    error.value = e.response?.data?.message || e.message || "Erreur lors de l'inscription."
  } finally {
    loading.value = false
  }
}

async function handleForgot() {
  error.value = ''
  forgotSuccess.value = ''
  loading.value = true
  try {
    await axios.post(`${API}/forgot-password`, {
      email: forgotEmail.value
    }, { headers: { Accept: 'application/json' } })
    forgotSuccess.value = 'Email envoyé ! Cliquez sur le lien dans votre boîte mail pour réinitialiser votre mot de passe.'
  } catch (e) {
    error.value = e.response?.data?.message || "Erreur lors de l'envoi."
  } finally {
    loading.value = false
  }
}

async function handleReset() {
  error.value = ''
  resetSuccess.value = ''
  loading.value = true
  try {
    await axios.post(`${API}/reset-password-token`, resetForm.value, {
      headers: { Accept: 'application/json' }
    })
    resetSuccess.value = 'Mot de passe réinitialisé avec succès ! Redirection...'
    setTimeout(() => {
      mode.value = 'login'
      // Clean URL params
      router.replace({ query: {} })
    }, 2000)
  } catch (e) {
    error.value = e.response?.data?.message || 'Token invalide ou expiré.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  display: flex;
  min-height: 100vh;
  font-family: 'DM Sans', sans-serif;
  background: #f8f9fb;
}

.auth-left {
  flex: 1;
  background: #0f172a;
  padding: 3rem;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 100vh;
}

.brand { display: flex; align-items: center; gap: 10px; }
.brand-name { color: white; font-size: 18px; font-weight: 600; letter-spacing: -0.3px; }

.hero-text { color: white; }
.hero-text h1 { font-size: 2.4rem; font-weight: 700; line-height: 1.2; letter-spacing: -1px; margin: 0 0 1rem; }
.hero-text p { color: #94a3b8; font-size: 1rem; line-height: 1.6; max-width: 380px; }

.stats-row { display: flex; gap: 2rem; }
.stat { display: flex; flex-direction: column; }
.stat-num { color: #1a56db; font-size: 1.8rem; font-weight: 700; letter-spacing: -1px; }
.stat-label { color: #64748b; font-size: 0.78rem; margin-top: 2px; }

.auth-right {
  flex: 1;
  width: 480px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  min-height: 100vh;
}

.auth-card {
  background: white;
  border-radius: 20px;
  padding: 2.75rem 3rem;
  max-width: 560px;
  width: 100%;
  box-shadow: 0 4px 24px rgba(0,0,0,0.06);
}

.tabs { display: flex; border-bottom: 1px solid #e2e8f0; margin-bottom: 1.5rem; }
.tab {
  flex: 1;
  padding: 0.75rem;
  background: none;
  border: none;
  font-size: 0.9rem;
  color: #94a3b8;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}
.tab.active { color: #1a56db; border-bottom-color: #1a56db; font-weight: 600; }

.form h2 { font-size: 1.4rem; font-weight: 700; color: #0f172a; margin: 0; }
.form-sub { color: #94a3b8; font-size: 0.875rem; margin: 4px 0 1.5rem; }

.field { display: flex; flex-direction: column; gap: 6px; margin-bottom: 1rem; }
.field label { font-size: 0.875rem; font-weight: 600; color: #374151; letter-spacing: 0.3px; }
.field input {
  padding: 0.8rem 1rem;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  font-size: 1rem;
  color: #0f172a;
  transition: border-color 0.2s;
  outline: none;
}
.field input:focus { border-color: #1a56db; }

.field-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.field-row .field { min-width: 0; margin-bottom: 1rem; }

.input-wrap { position: relative; }
.input-wrap input { width: 100%; padding-right: 2.5rem; box-sizing: border-box; }
.eye-btn {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: #94a3b8;
  cursor: pointer;
  padding: 0;
}

.error-msg {
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #dc2626;
  padding: 0.6rem 0.875rem;
  border-radius: 8px;
  font-size: 0.85rem;
  margin-bottom: 1rem;
}

.success-msg {
  background: #d1fae5;
  border: 1px solid #a7f3d0;
  color: #065f46;
  padding: 0.6rem 0.875rem;
  border-radius: 8px;
  font-size: 0.85rem;
  margin-bottom: 1rem;
}

.btn-primary {
  width: 100%;
  padding: 0.9rem;
  background: #1a56db;
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
.btn-primary:hover { background: #1d4ed8; }
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.forgot-link {
  text-align: right;
  margin-top: -0.5rem;
  margin-bottom: 1rem;
}
.forgot-link a {
  font-size: 0.8rem;
  color: #1a56db;
  cursor: pointer;
  text-decoration: none;
}
.forgot-link a:hover { text-decoration: underline; }

.btn-back {
  width: 100%;
  padding: 0.6rem;
  background: none;
  border: none;
  color: #94a3b8;
  font-size: 0.85rem;
  cursor: pointer;
  margin-top: 0.5rem;
}
.btn-back:hover { color: #374151; }

@media (max-width: 768px) {
  .auth-left { display: none; }
  .auth-right { width: 100%; }
}
</style>
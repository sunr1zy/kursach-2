<template>
  <div class="wrap">
    <div class="card">
      <h1 class="title">Вход</h1>

      <form class="form" @submit.prevent="submit">
        <label>Email</label>
        <input v-model="email" type="email" required placeholder="you@example.com" />

        <label>Пароль</label>
        <input v-model="password" type="password" required placeholder="••••••••" />

        <button class="primary full" type="submit" :disabled="loading">
          {{ loading ? 'Входим…' : 'Войти' }}
        </button>

        <p v-if="error" class="error">{{ error }}</p>
      </form>

      <div class="hint">
        Для теста: <code>admin@example.com</code> / <code>admin</code>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../store'

const email = ref('admin@example.com')
const password = ref('admin')
const error = ref('')
const loading = ref(false)

const auth = useAuth()
const router = useRouter()

const submit = async () => {
  error.value = ''
  loading.value = true
  try {
    await auth.login(email.value, password.value)
    router.push('/dashboard')
  } catch (e) {
    error.value = 'Неверный логин или пароль'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.wrap{
  min-height: 100vh;
  display:flex; align-items:center; justify-content:center;
  padding: 40px 16px;
}
.card{
  width: 100%;
  max-width: 380px;
  background: var(--card);
  border: 1px solid var(--ring);
  border-radius: 18px;
  box-shadow: 0 24px 60px rgba(31,42,68,.08);
  padding: 22px 20px;
}
.title{
  margin: 2px 2px 14px;
  font-size: 22px; font-weight: 900; color:#1F2A44;
}
.form{ display:flex; flex-direction:column; gap:10px; }
label{ font-weight:700; color:#1F2A44; font-size:13px; }
input{
  border:1px solid var(--ring);
  border-radius: 12px;
  padding:10px 12px;
  outline:none; background:#fff;
}
input:focus{ box-shadow: 0 0 0 3px rgba(91,102,247,.15); }

button.primary{
  background: var(--primary);
  border:1px solid var(--primary);
  color:#fff; border-radius:12px; padding:12px 14px; margin-top:6px;
}
button.primary:disabled{ opacity:.7; cursor:not-allowed; }
.full{ width:100%; }

.error{
  color:#D92D20; margin:4px 2px 0;
}
.hint{
  margin-top:12px; color:var(--muted); font-size:12px;
  background:#FBFCFF; border:1px dashed var(--ring); border-radius:12px; padding:8px 10px;
}
code{ background:#F2F4FF; padding:2px 6px; border-radius:8px; }
</style>

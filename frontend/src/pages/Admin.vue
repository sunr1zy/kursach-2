<template>
  <div class="page">
    <TopBar>
      <template #left>
        <span class="brand">Админ-панель</span>
      </template>

      <router-link to="/dashboard">
        <button class="ghost">Дашборд</button>
      </router-link>
      <button class="primary" @click="logout">Выйти</button>
    </TopBar>

    <div class="container">
      <!-- Создать партнёра -->
      <div class="panel">
        <div class="panel-title">Создать партнёра</div>
        <form class="row" @submit.prevent="createPartner">
          <input v-model="form.name" placeholder="Имя" required />
          <input v-model="form.email" placeholder="Email" required />
          <input v-model="form.password" placeholder="Пароль" required />
          <label class="check">
            <input type="checkbox" v-model="form.is_admin" /> Админ
          </label>
          <button class="primary" type="submit">Создать</button>
        </form>
      </div>

      <!-- Список партнёров -->
      <div class="panel">
        <div class="panel-title">Партнёры</div>
        <ul class="list">
          <li v-for="p in partners" :key="p.id" class="item">
            <div class="left">
              <div class="title">
                #{{ p.id }} — {{ p.name }}
                <span v-if="p.is_admin" class="badge">admin</span>
              </div>
              <div class="sub">{{ p.email }}</div>
            </div>

            <div class="right">
              <button class="ghost" @click="copyId(p.id)">скопировать ID</button>
            </div>
          </li>
        </ul>
      </div>

      <!-- Атрибуции -->
      <div class="panel">
        <div class="panel-title">Назначить атрибуции</div>
        <form class="row" @submit.prevent="addAttr">
          <input v-model.number="attr.partner_id" placeholder="ID партнёра" required />
          <input v-model="attr.promo_code" placeholder="Промокод (опц.)" />
          <input v-model="attr.utm_tag" placeholder="UTM тег/фрагмент (опц.)" />
          <button class="primary" type="submit">Добавить</button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useAuth } from '../store'
import TopBar from '../components/TopBar.vue'

const partners = ref([])
const form = reactive({ name: '', email: '', password: '', is_admin: false })
const attr = reactive({ partner_id: null, promo_code: '', utm_tag: '' })
const auth = useAuth()
const router = useRouter()

const load = async () => {
  const { data } = await api.get('/admin/partners')
  partners.value = data
}

const createPartner = async () => {
  await api.post('/admin/partners', form)
  Object.assign(form, { name: '', email: '', password: '', is_admin: false })
  await load()
}

const addAttr = async () => {
  await api.post('/admin/partners/attributions', attr)
  Object.assign(attr, { partner_id: null, promo_code: '', utm_tag: '' })
}

const logout = () => { auth.logout(); router.push('/login') }

const copyId = async (id) => {
  try { await navigator.clipboard.writeText(String(id)) } catch {}
}

onMounted(load)
</script>

<style scoped>
.page { min-height:100%; }
.container{
  max-width: 1200px;
  margin: 8px auto 28px;
  padding: 0 12px;
}

.panel{
  background: var(--card);
  border: 1px solid var(--ring);
  border-radius: 16px;
  padding: 16px;
  box-shadow: 0 12px 26px rgba(31,42,68,.06);
  margin-bottom: 14px;
}
.panel-title{ font-weight:900; color:#1F2A44; margin-bottom:12px; }

.row{ display:flex; gap:10px; flex-wrap:wrap; }
input{
  border:1px solid var(--ring);
  border-radius: 12px;
  padding:10px 12px; min-width: 180px; background:#fff;
}
input:focus{ box-shadow: 0 0 0 3px rgba(91,102,247,.12); }
.check{ display:flex; align-items:center; gap:6px; color:#1F2A44; font-weight:700; }

button.primary{
  background: var(--primary);
  border:1px solid var(--primary);
  color:#fff; border-radius:12px; padding:10px 14px;
}
button.ghost{
  background:#fff; border:1px solid var(--ring); border-radius:12px; padding:10px 12px;
}

/* список партнёров */
.list{ list-style:none; padding:0; margin:0; display:flex; flex-direction:column; gap:8px; }
.item{
  display:flex; align-items:center; justify-content:space-between;
  border:1px solid var(--ring); border-radius:14px; padding:12px 14px; background:#fff;
}
.title{ font-weight:800; color:#1F2A44; display:flex; align-items:center; gap:6px; }
.sub{ color:var(--muted); font-size:13px; }
.badge{
  font-size:11px; color:#5B66F7; background:#EEF0FF; border:1px solid #E2E6FF;
  padding:2px 6px; border-radius: 999px;
}
.right{ display:flex; gap:8px; }
</style>

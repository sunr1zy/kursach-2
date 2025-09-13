<template>
  <div class="page">
    <TopBar>
      <template #left>
        <span class="brand">UTM & Promocode Analytics</span>
      </template>

      <!-- кнопки справа -->
      <button class="ghost" v-if="auth.is_admin" @click="goAdmin">Админка</button>
      <button class="primary" @click="logout">Выйти</button>
    </TopBar>

    <div class="container">
      <!-- заголовок вместо фильтров -->
      <div class="panel">
        <div class="panel-title">Дашборд партнёра</div>
      </div>

      <!-- общий -->
      <SectionTitle>Итого (все атрибуции)</SectionTitle>
      <div class="grid">
        <StatsCard label="Атрибутировано пользователей" :value="overall.users_attributed" />
        <StatsCard label="Плательщики" :value="overall.payers_count" />
        <StatsCard label="Первых оплат" :value="overall.first_payments_count" />
        <StatsCard label="Выручка (₽) всего" :value="fmt(overall.total_revenue_rub)" />
        <StatsCard label="Подписки (₽)" :value="fmt(overall.revenue_subscriptions_rub)" />
        <StatsCard label="Токены (₽)" :value="fmt(overall.revenue_tokens_rub)" />
      </div>

      <!-- промо -->
      <template v-if="promo">
        <SectionTitle style="margin-top:14px;">Промокоды</SectionTitle>
        <div class="grid">
          <StatsCard label="Атрибутировано пользователей" :value="promo.users_attributed" />
          <StatsCard label="Плательщики" :value="promo.payers_count" />
          <StatsCard label="Первых оплат" :value="promo.first_payments_count" />
          <StatsCard label="Выручка (₽) всего" :value="fmt(promo.total_revenue_rub)" />
          <StatsCard label="Подписки (₽)" :value="fmt(promo.revenue_subscriptions_rub)" />
          <StatsCard label="Токены (₽)" :value="fmt(promo.revenue_tokens_rub)" />
        </div>
      </template>

      <!-- utm -->
      <template v-if="utm">
        <SectionTitle style="margin-top:14px;">UTM</SectionTitle>
        <div class="grid">
          <StatsCard label="Атрибутировано пользователей" :value="utm.users_attributed" />
          <StatsCard label="Плательщики" :value="utm.payers_count" />
          <StatsCard label="Первых оплат" :value="utm.first_payments_count" />
          <StatsCard label="Выручка (₽) всего" :value="fmt(utm.total_revenue_rub)" />
          <StatsCard label="Подписки (₽)" :value="fmt(utm.revenue_subscriptions_rub)" />
          <StatsCard label="Токены (₽)" :value="fmt(utm.revenue_tokens_rub)" />
        </div>
      </template>

      <!-- график по ИТОГО -->
      <SectionTitle style="margin-top:14px;">Динамика выручки (₽)</SectionTitle>
      <div class="timeline">
        <div
          v-for="p in overall.timeline"
          :key="p.date"
          class="bar"
          :title="new Date(p.date).toISOString().slice(0,10)+' — '+fmt(p.amount_rub)"
        >
          <div class="fill" :style="{ height: scale(overall.timeline, p.amount_rub)+'px' }"></div>
          <span class="tick">{{ new Date(p.date).toISOString().slice(5,10) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, defineComponent, h } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useAuth } from '../store'
import StatsCard from '../components/StatsCard.vue'
import TopBar from '../components/TopBar.vue'

const SectionTitle = defineComponent({
  name: 'SectionTitle',
  setup(_, { slots }) {
    return () => h('h3', { class: 'section' }, slots.default?.())
  }
})

const auth = useAuth()
const router = useRouter()

const overall = ref({
  users_attributed:0, payers_count:0, first_payments_count:0,
  total_revenue_rub:0, revenue_subscriptions_rub:0, revenue_tokens_rub:0, timeline:[]
})
const promo   = ref(null)
const utm     = ref(null)

const fmt = (n) => (Number(n||0)).toLocaleString('ru-RU', { maximumFractionDigits: 2 })

const scale = (timeline, v) => {
  const nums = timeline.map(t => Number(t.amount_rub) || 0)
  const max  = Math.max(1, ...nums)
  const h    = (Number(v) || 0) / max * 180
  return Math.max(12, Math.round(h))
}

const load = async () => {
  // Бэк теперь игнорирует тело — можно слать {}, считаем за всё время
  const { data } = await api.post('/stats/summary', {})

  overall.value = {
    users_attributed: data.users_attributed || 0,
    payers_count: data.payers_count || 0,
    first_payments_count: data.first_payments_count || 0,
    total_revenue_rub: data.total_revenue_rub || 0,
    revenue_subscriptions_rub: data.revenue_subscriptions_rub || 0,
    revenue_tokens_rub: data.revenue_tokens_rub || 0,
    timeline: (data.timeline || []).map(p => ({ ...p, date: new Date(p.date) }))
  }

  promo.value = data.by_promo ? {
    ...data.by_promo,
    timeline: (data.by_promo.timeline || []).map(p => ({ ...p, date: new Date(p.date) }))
  } : null

  utm.value = data.by_utm ? {
    ...data.by_utm,
    timeline: (data.by_utm.timeline || []).map(p => ({ ...p, date: new Date(p.date) }))
  } : null
}

const logout = () => { auth.logout(); router.push('/login') }
const goAdmin = () => router.push('/admin')

load()
</script>

<style scoped>
.page { min-height:100%; }
.container{
  max-width: 1200px;
  margin: 8px auto 32px;
  padding: 0 12px;
}
.panel{
  background: var(--card);
  border: 1px solid var(--ring);
  border-radius: 16px;
  padding: 16px;
  box-shadow: 0 12px 26px rgba(31,42,68,.06);
  margin-bottom: 8px;
}
.panel-title{ font-weight:800; color:#1F2A44; margin-bottom:10px; }

.section{
  margin: 18px 0 12px;
  font-size: 18px;
  font-weight: 900;
  color:#1F2A44;
}

.grid{
  display:grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.timeline{
  position: relative;
  display:flex;
  align-items:flex-end;
  gap:10px;
  height: 220px;
  padding: 16px 14px;
  border:1px solid var(--ring);
  border-radius: 16px;
  background: linear-gradient(180deg, #ffffff 0%, #F7F8FF 100%);
  box-shadow: 0 12px 26px rgba(31,42,68,.05);
  overflow-x:auto;
}
.timeline::before{
  content:"";
  position:absolute; inset:0; border-radius:16px; pointer-events:none;
  background:
    repeating-linear-gradient(
      to bottom,
      rgba(91,102,247,0.06) 0,
      rgba(91,102,247,0.06) 1px,
      transparent 1px,
      transparent 36px
    );
}
.bar{ display:flex; flex-direction:column; align-items:center; gap:8px; min-width:28px; }
.fill{
  display:block;
  width:18px;
  border-radius: 8px 8px 4px 4px;
  background: linear-gradient(180deg, var(--primary) 0%, var(--primary-600) 100%);
  box-shadow: 0 8px 16px rgba(91,102,247,.20);
  transition:.2s ease;
}
.bar:hover .fill{ transform: translateY(-3px); }
.tick{ font-size:11px; color: var(--muted); }

@media (max-width: 980px){
  .grid{ grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 620px){
  .grid{ grid-template-columns: 1fr; }
}
</style>

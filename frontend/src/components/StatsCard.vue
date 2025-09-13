<template>
  <div class="card">
    <div class="label">{{ label }}</div>
    <div class="value">{{ value }}</div>
  </div>
</template>

<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], default: '' },
})
</script>

<style scoped>
.card{
  background: var(--card);
  border: 1px solid var(--ring);
  border-radius: 16px;
  padding: 14px 16px;
  box-shadow: 0 14px 28px rgba(31,42,68,.05);
  min-height: 82px;
  display:flex; flex-direction:column; justify-content:center;
}
.label{ font-size: 13px; color: var(--muted); margin-bottom: 6px; }
.value{ font-size: 22px; font-weight: 800; color:#1F2A44; }
</style>

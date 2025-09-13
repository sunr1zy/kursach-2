<template>
  <header class="topbar">
    <div class="left">
      <slot name="left">
        <span class="brand">UTM & Promocode Analytics</span>
      </slot>
    </div>
    <div class="right">
      <slot />
    </div>
  </header>
</template>

<script setup>
</script>

<style scoped>
.topbar{
  max-width: 1200px;
  margin: 24px auto 10px;
  padding: 14px 18px;
  background: var(--card);
  border: 1px solid var(--ring);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  box-shadow: 0 12px 30px rgba(31,42,68,.04);
}
.brand{
  font-weight: 800;
  color: #1F2A44;
  letter-spacing: .2px;
}
.right{ display:flex; gap:10px; align-items:center; }
</style>

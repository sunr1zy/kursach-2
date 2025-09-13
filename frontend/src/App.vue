<template>
  <router-view />
</template>

<script setup>
// пусто
</script>

<style>
:root{
  --primary: #5B66F7;
  --primary-600:#6E7CFF;
  --surface: #ffffff;
  --muted: #7682A3;
  --card: #ffffff;
  --ring: #EEF0FF;
}

html,body,#app{
  height:100%;
}

body{
  margin:0;
  font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, "Helvetica Neue", Arial, "Noto Sans", "Apple Color Emoji","Segoe UI Emoji","Segoe UI Symbol", sans-serif;
  color:#101828;

  background:
    radial-gradient(1200px 800px at -10% -10%, #F5F7FF 0%, rgba(245,247,255,0) 60%),
    radial-gradient(1000px 700px at 110% -20%, #F3F6FF 0%, rgba(243,246,255,0) 60%),
    linear-gradient(#FAFBFF, #F9FAFF);
}

button{
  cursor:pointer;
  border:1px solid var(--ring);
  background: var(--surface);
  color:#1F2A44;
  border-radius: 10px;
  padding:10px 14px;
  line-height: 1;
  transition: .15s ease;
}
button:hover{ box-shadow: 0 6px 18px rgba(91,102,247,.12); transform: translateY(-1px); }
button.primary{
  background: var(--primary);
  border-color: var(--primary);
  color:#fff;
}
button.ghost{
  background: #fff;
}
label{ color:#1F2A44; font-weight:600; }
input[type="date"]{
  border:1px solid var(--ring); border-radius:10px; padding:8px 10px; background:#fff; color:#1F2A44;
}
</style>

<script setup lang="ts">
const menuOpen = ref(false);
const route = useRoute();

// Close the mobile menu whenever we navigate.
watch(() => route.fullPath, () => (menuOpen.value = false));
</script>

<template>
  <div class="shell">
    <header class="bar">
      <NuxtLink to="/" class="brand">◐ CLEARCUT</NuxtLink>

      <nav class="nav">
        <NuxtLink to="/">Tool</NuxtLink>
        <NuxtLink to="/pricing">Pricing</NuxtLink>
        <NuxtLink to="/api">API</NuxtLink>
        <NuxtLink to="/about">About</NuxtLink>
      </nav>

      <NuxtLink to="/" class="btn solid cta-desktop">Start free</NuxtLink>

      <button
        class="burger"
        :class="{ open: menuOpen }"
        :aria-expanded="menuOpen"
        aria-label="Toggle menu"
        aria-controls="mobile-menu"
        @click="menuOpen = !menuOpen"
      >
        <span></span><span></span><span></span>
      </button>
    </header>

    <!-- mobile dropdown -->
    <div id="mobile-menu" class="mobile-menu" :class="{ open: menuOpen }">
      <div class="mm-inner">
        <NuxtLink to="/">Tool</NuxtLink>
        <NuxtLink to="/pricing">Pricing</NuxtLink>
        <NuxtLink to="/api">API</NuxtLink>
        <NuxtLink to="/about">About</NuxtLink>
        <NuxtLink to="/" class="btn solid mm-cta">Start free</NuxtLink>
      </div>
    </div>

    <slot />

    <footer class="foot">
      <div class="foot-wrap">
        <div class="foot-top">
          <div class="foot-brand">
            <div class="brand">◐ CLEARCUT</div>
            <p class="foot-tag">Drop it. Cut it. Done.</p>
          </div>
          <nav class="foot-cols">
            <div class="foot-col">
              <h4>Product</h4>
              <NuxtLink to="/">Background remover</NuxtLink>
              <NuxtLink to="/pricing">Batch mode</NuxtLink>
              <NuxtLink to="/api">API</NuxtLink>
              <NuxtLink to="/pricing">Pricing</NuxtLink>
            </div>
            <div class="foot-col">
              <h4>Company</h4>
              <NuxtLink to="/about">About</NuxtLink>
              <a href="#">Blog</a>
              <a href="#">Contact</a>
            </div>
            <div class="foot-col">
              <h4>Legal</h4>
              <a href="#">Privacy</a>
              <a href="#">Terms</a>
            </div>
          </nav>
        </div>
        <div class="foot-bottom">
          <span>© {{ new Date().getFullYear() }} ClearCut. Runs on-device — your images never leave the building.</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.shell { min-height: 100vh; display: flex; flex-direction: column; }
.shell > :slotted(*) { flex: 1; }

.bar { max-width: 1180px; margin: 0 auto; width: 100%; display: flex; align-items: center; justify-content: space-between; padding: var(--md); }
.brand { text-decoration: none; }
.nav { display: flex; gap: var(--md); font-weight: 500; font-size: 0.92rem; }
.nav a { text-decoration: none; padding-bottom: 2px; border-bottom: 2px solid transparent; }
.nav a:hover { border-bottom-color: var(--ink); }
.nav a.router-link-exact-active { border-bottom-color: var(--ink); }

/* burger — hidden on desktop */
.burger { display: none; flex-direction: column; justify-content: center; gap: 5px; width: 44px; height: 44px; padding: 0 10px; background: transparent; border: none; cursor: pointer; }
.burger span { height: 2.5px; width: 100%; background: var(--ink); border-radius: 2px; transition: transform 0.25s cubic-bezier(.2,.8,.2,1), opacity 0.2s; }
.burger.open span:nth-child(1) { transform: translateY(7.5px) rotate(45deg); }
.burger.open span:nth-child(2) { opacity: 0; }
.burger.open span:nth-child(3) { transform: translateY(-7.5px) rotate(-45deg); }

/* mobile menu — hidden on desktop */
.mobile-menu { display: none; }

.foot { background: var(--ink); color: var(--paper); margin-top: var(--xl); }
.foot-wrap { max-width: 1180px; margin: 0 auto; padding: var(--lg) var(--md) var(--md); }
.foot-top { display: flex; justify-content: space-between; gap: var(--lg); flex-wrap: wrap; padding-bottom: var(--lg); border-bottom: 1px solid oklch(0.4 0.04 50); }
.foot-brand .brand { color: var(--paper); }
.foot-tag { font-family: "Unbounded", sans-serif; font-weight: 600; font-size: clamp(1.4rem, 4vw, 2.2rem); letter-spacing: -0.03em; margin-top: var(--sm); max-width: 12ch; line-height: 1; color: var(--bg); }
.foot-cols { display: flex; gap: var(--lg); flex-wrap: wrap; }
.foot-col { display: flex; flex-direction: column; gap: 10px; }
.foot-col h4 { font-size: 0.74rem; letter-spacing: 0.14em; text-transform: uppercase; color: oklch(0.7 0.06 55); font-weight: 700; margin-bottom: 2px; }
.foot-col a { color: oklch(0.92 0.01 80); text-decoration: none; font-weight: 500; font-size: 0.95rem; transition: color 0.15s; }
.foot-col a:hover { color: var(--bg); }
.foot-bottom { display: flex; justify-content: space-between; align-items: center; gap: var(--md); flex-wrap: wrap; padding-top: var(--md); font-size: 0.86rem; color: oklch(0.78 0.03 60); }

@media (max-width: 760px) {
  .nav, .cta-desktop { display: none; }
  .burger { display: flex; }

  .mobile-menu { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.3s cubic-bezier(.2,.8,.2,1); }
  .mobile-menu.open { grid-template-rows: 1fr; }
  .mm-inner { overflow: hidden; display: flex; flex-direction: column; gap: 4px; padding: 0 var(--md); }
  .mobile-menu.open .mm-inner { padding-bottom: var(--md); }
  .mm-inner a { text-decoration: none; font-family: "Unbounded", sans-serif; font-weight: 700; font-size: 1.4rem; padding: 10px 0; border-bottom: 1px solid var(--line); }
  .mm-inner a:last-of-type { border-bottom: none; }
  .mm-cta { justify-content: center; font-family: "Sora", sans-serif; font-size: 1rem; margin-top: 8px; }

  .foot-top { flex-direction: column; gap: var(--md); }
}
@media (prefers-reduced-motion: reduce) {
  .mobile-menu { transition: none; }
  .burger span { transition: none; }
}
</style>

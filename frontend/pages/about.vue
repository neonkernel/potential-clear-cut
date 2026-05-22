<script setup lang="ts">
useHead({ title: "About — ClearCut" });

const stats = [
  { n: "12M+", l: "images cut" },
  { n: "0.8s", l: "median cut time" },
  { n: "0", l: "images stored" },
  { n: "190", l: "countries served" },
];

const principles = [
  { t: "On-device or nothing", d: "Your images never touch a third-party AI service. We run the model ourselves and delete the original the instant we hand back the cut-out." },
  { t: "Charge for value, not hostage", d: "Previews are free forever. We only ask for money when you need the crisp, full-resolution file — never to unlock something you already made." },
  { t: "Fast is a feature", d: "A warm model and a persistent session mean no cold-start tax. The slowest part of the flow should be you dragging the slider." },
  { t: "No dark patterns", d: "No surprise renewals, no buried unsubscribe, no watermark ransom. The product earns the upgrade." },
];

const team = [
  { name: "Mara Vidanić", role: "Founder, ex-imaging", initials: "MV" },
  { name: "Tomás Okafor", role: "ML & the cut-out engine", initials: "TO" },
  { name: "Lena Hartmann", role: "Design & front-of-house", initials: "LH" },
  { name: "Devraj Nair", role: "Infra & the API", initials: "DN" },
];
</script>

<template>
  <main class="wrap">
    <section class="head">
      <p class="eyebrow">About</p>
      <h1 class="h2">We deleted the<br />background industry's<br />busywork.</h1>
      <p class="lead">ClearCut started as an internal tool to stop paying per-image fees for something a good model can do locally. It worked so well we shipped it.</p>
    </section>

    <section class="stats">
      <div v-for="s in stats" :key="s.l" class="stat">
        <span class="n">{{ s.n }}</span>
        <span class="l">{{ s.l }}</span>
      </div>
    </section>

    <section class="story">
      <div class="story-col">
        <p class="eyebrow">Why we built it</p>
        <h2 class="h2 small">A cut-out shouldn't<br />cost a meeting.</h2>
      </div>
      <div class="story-col prose">
        <p>Every background remover we tried did one of three annoying things: uploaded your images to someone else's cloud, charged a credit for every click, or slapped a watermark on the result until you paid.</p>
        <p>So we built the opposite. The model runs on our own machines. Previewing is unlimited and free. And when you need the real, full-resolution file, you pay once — by the image or on a plan — and that's the whole deal.</p>
        <p>No credits. No surprise renewals. No images sitting in a bucket somewhere. Drop it, cut it, done.</p>
      </div>
    </section>

    <section class="principles">
      <h2 class="h2 ph">What we stand on.</h2>
      <div class="grid">
        <article v-for="(p, i) in principles" :key="p.t" class="prin">
          <span class="pn">{{ String(i + 1).padStart(2, "0") }}</span>
          <h3 class="h3">{{ p.t }}</h3>
          <p>{{ p.d }}</p>
        </article>
      </div>
    </section>

    <section class="team">
      <h2 class="h2 ph">The four of us.</h2>
      <div class="grid people">
        <article v-for="m in team" :key="m.name" class="person">
          <div class="avatar" aria-hidden="true">{{ m.initials }}</div>
          <h3 class="name">{{ m.name }}</h3>
          <p class="role">{{ m.role }}</p>
        </article>
      </div>
    </section>

    <section class="closer">
      <h2 class="h2">Try it on something<br />of yours.</h2>
      <NuxtLink to="/" class="btn solid big">Open the tool →</NuxtLink>
    </section>
  </main>
</template>

<style scoped>
.head { padding: var(--lg) 0 var(--md); }
.head .h2 { margin: var(--sm) 0; }

.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: var(--md); padding: var(--md) 0 var(--xl); }
.stat { display: flex; flex-direction: column; }
.stat .n { font-family: "Unbounded", sans-serif; font-weight: 900; font-size: clamp(2.2rem, 5vw, 3.4rem); letter-spacing: -0.04em; line-height: 1; }
.stat .l { font-weight: 600; opacity: 0.8; margin-top: 6px; }

.story { display: grid; grid-template-columns: 0.8fr 1.2fr; gap: var(--lg); padding-bottom: var(--xl); }
.h2.small { font-size: clamp(1.8rem, 4vw, 2.8rem); margin-top: var(--sm); }
.prose { display: flex; flex-direction: column; gap: var(--md); }
.prose p { font-size: 1.1rem; font-weight: 500; max-width: 62ch; }

.principles { padding-bottom: var(--xl); }
.ph { margin-bottom: var(--md); }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: var(--md); }
.prin { background: var(--bg-2); border-radius: 18px; padding: var(--md); }
.pn { font-family: "Unbounded", sans-serif; font-weight: 900; color: var(--accent); }
.prin .h3 { margin: 8px 0 6px; }
.prin p { font-weight: 500; max-width: 40ch; }

.team { padding-bottom: var(--xl); }
.people { grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); }
.person { background: var(--ink); color: var(--paper); border-radius: 18px; padding: var(--md); }
.avatar { width: 56px; height: 56px; border-radius: 50%; background: var(--accent); color: var(--paper); display: grid; place-items: center; font-family: "Unbounded", sans-serif; font-weight: 700; margin-bottom: var(--sm); }
.name { font-family: "Unbounded", sans-serif; font-weight: 700; font-size: 1.1rem; }
.role { font-weight: 500; color: oklch(0.82 0.03 60); margin-top: 4px; }

.closer { display: flex; justify-content: space-between; align-items: center; gap: var(--md); flex-wrap: wrap; background: var(--paper); border-radius: 24px; padding: var(--lg); margin-bottom: var(--xl); }
.btn.big { padding: 16px 30px; font-size: 1.05rem; }

@media (max-width: 760px) {
  .story { grid-template-columns: 1fr; gap: var(--md); }
}
</style>

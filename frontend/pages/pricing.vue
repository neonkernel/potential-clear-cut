<script setup lang="ts">
useHead({ title: "Pricing — ClearCut" });

const annual = ref(true);

const tiers = [
  {
    name: "Free",
    blurb: "For trying it out and one-off cut-outs.",
    monthly: 0,
    annual: 0,
    cta: "Start free",
    to: "/",
    featured: false,
    points: [
      "Unlimited previews",
      "Downloads capped at 144p",
      "Drag before / after compare",
      "Runs on-device — nothing uploaded",
    ],
  },
  {
    name: "Pro",
    blurb: "For sellers and creators shipping daily.",
    monthly: 9,
    annual: 7,
    cta: "Go Pro",
    to: "/",
    featured: true,
    points: [
      "Unlimited full-resolution exports",
      "Batch up to 30 images at once",
      "PNG + WebP transparent output",
      "No watermark, ever",
      "Edge-refine for hair & fur",
    ],
  },
  {
    name: "Business",
    blurb: "For teams and automated pipelines.",
    monthly: 39,
    annual: 31,
    cta: "Talk to us",
    to: "/api",
    featured: false,
    points: [
      "Everything in Pro",
      "10,000 images / month",
      "Full REST API + keys",
      "Priority engine queue",
      "5 team seats included",
    ],
  },
];

const faqs = [
  {
    q: "What does “on-device” actually mean?",
    a: "Every cut-out is computed on our server's own GPU/CPU — your images are never sent to a third-party AI service, and originals are discarded the moment the PNG is returned.",
  },
  {
    q: "Why is the free tier limited to 144p?",
    a: "The model runs at full resolution either way, but free downloads are downscaled to 144px tall. It's enough to preview the cut, and it keeps the lights on for the unlimited free previews.",
  },
  {
    q: "Can I just pay per image?",
    a: "Yes — $2 unlocks a single full-resolution export, no subscription. Great if you only need the occasional clean copy.",
  },
  {
    q: "Do you offer refunds?",
    a: "If the cut-out isn't usable, we'll refund the unlock or credit your account. No drama.",
  },
];

const open = ref<number | null>(0);
</script>

<template>
  <main class="wrap">
    <section class="head">
      <p class="eyebrow">Pricing</p>
      <h1 class="h2">Pay only when<br />you need it crisp.</h1>
      <p class="lead">Previews are free forever. Full-resolution downloads are where we charge — by the image, or unlimited on a plan.</p>

      <div class="toggle" role="group" aria-label="Billing period">
        <button :class="{ on: !annual }" @click="annual = false">Monthly</button>
        <button :class="{ on: annual }" @click="annual = true">
          Annual <span class="save">2 months free</span>
        </button>
      </div>
    </section>

    <section class="tiers">
      <article
        v-for="t in tiers"
        :key="t.name"
        class="tier"
        :class="{ featured: t.featured }"
      >
        <span v-if="t.featured" class="flag">Most popular</span>
        <h2 class="h3">{{ t.name }}</h2>
        <p class="blurb">{{ t.blurb }}</p>
        <div class="price">
          <span class="amt">${{ annual ? t.annual : t.monthly }}</span>
          <span class="per" v-if="t.monthly > 0">/mo</span>
        </div>
        <p class="billed" v-if="t.monthly > 0">
          {{ annual ? `billed $${t.annual * 12}/yr` : "billed monthly" }}
        </p>
        <p class="billed" v-else>free forever</p>

        <NuxtLink :to="t.to" class="btn" :class="t.featured ? 'paper' : 'ghost'">
          {{ t.cta }}
        </NuxtLink>

        <ul class="points">
          <li v-for="p in t.points" :key="p">{{ p }}</li>
        </ul>
      </article>
    </section>

    <section class="payg">
      <div>
        <p class="eyebrow">No subscription?</p>
        <h2 class="h3">Pay as you go — $2 per full-res image.</h2>
        <p class="lead">Unlock individual cut-outs straight from the tool. No account required.</p>
      </div>
      <NuxtLink to="/" class="btn solid">Open the tool</NuxtLink>
    </section>

    <section class="faq">
      <h2 class="h2 faq-h">Questions.</h2>
      <div class="faq-list">
        <div
          v-for="(f, i) in faqs"
          :key="f.q"
          class="qa"
          :class="{ open: open === i }"
        >
          <button class="q" @click="open = open === i ? null : i">
            <span>{{ f.q }}</span>
            <span class="chev">{{ open === i ? "–" : "+" }}</span>
          </button>
          <div class="a-wrap">
            <p class="a">{{ f.a }}</p>
          </div>
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
.head { padding: var(--lg) 0 var(--md); }
.head .h2 { margin: var(--sm) 0; }
.head .lead { margin-bottom: var(--md); }

.toggle { display: inline-flex; background: var(--bg-2); border-radius: 999px; padding: 4px; gap: 4px; }
.toggle button { border: none; background: transparent; font-family: "Sora", sans-serif; font-weight: 600; padding: 10px 18px; border-radius: 999px; cursor: pointer; color: var(--ink); display: inline-flex; align-items: center; gap: 8px; transition: background 0.18s; }
.toggle button.on { background: var(--ink); color: var(--paper); }
.save { font-size: 0.72rem; background: var(--accent); color: var(--paper); padding: 2px 8px; border-radius: 999px; }

.tiers { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: var(--md); padding: var(--md) 0 var(--xl); align-items: start; }
.tier { background: var(--bg-2); border: 1.5px solid var(--line); border-radius: 20px; padding: var(--md); display: flex; flex-direction: column; gap: 10px; position: relative; }
.tier.featured { background: var(--ink); color: var(--paper); border-color: var(--ink); transform: translateY(-8px); box-shadow: 0 30px 60px -30px oklch(0.2 0.05 50 / 0.6); }
.tier.featured .blurb, .tier.featured .billed { color: oklch(0.82 0.03 60); }
.flag { position: absolute; top: -12px; left: var(--md); background: var(--accent); color: var(--paper); font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; padding: 5px 12px; border-radius: 999px; }
.blurb { font-weight: 500; min-height: 2.6em; }
.price { display: flex; align-items: baseline; gap: 4px; margin-top: 4px; }
.amt { font-family: "Unbounded", sans-serif; font-weight: 900; font-size: 2.6rem; letter-spacing: -0.04em; }
.per { font-weight: 600; opacity: 0.7; }
.billed { font-size: 0.85rem; opacity: 0.75; margin-bottom: 6px; }
.tier .btn { justify-content: center; margin: 4px 0 8px; }
.tier.featured .btn.paper:hover { box-shadow: 0 10px 24px -10px oklch(0 0 0 / 0.5); }
.points { list-style: none; padding: 0; display: flex; flex-direction: column; gap: 10px; }
.points li { font-weight: 500; padding-left: 26px; position: relative; }
.points li::before { content: "◐"; position: absolute; left: 0; color: var(--accent); font-weight: 700; }
.tier.featured .points li::before { color: var(--bg); }

.payg { display: flex; justify-content: space-between; align-items: center; gap: var(--md); flex-wrap: wrap; background: var(--paper); border-radius: 20px; padding: var(--lg); margin-bottom: var(--xl); }
.payg .lead { margin-top: 6px; }

.faq { padding-bottom: var(--xl); }
.faq-h { margin-bottom: var(--md); }
.faq-list { display: flex; flex-direction: column; gap: var(--sm); max-width: 820px; }
.qa { background: var(--bg-2); border-radius: 16px; overflow: hidden; }
.q { width: 100%; display: flex; justify-content: space-between; align-items: center; gap: var(--md); text-align: left; background: transparent; border: none; cursor: pointer; padding: 18px 22px; font-family: "Sora", sans-serif; font-weight: 600; font-size: 1.05rem; color: var(--ink); }
.chev { font-family: "Unbounded", sans-serif; font-size: 1.4rem; line-height: 1; }
.a-wrap { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.28s cubic-bezier(.2,.8,.2,1); }
.qa.open .a-wrap { grid-template-rows: 1fr; }
.a { overflow: hidden; padding: 0 22px; font-weight: 500; max-width: 65ch; }
.qa.open .a { padding-bottom: 20px; }

@media (max-width: 760px) {
  .tier.featured { transform: none; }
}
</style>

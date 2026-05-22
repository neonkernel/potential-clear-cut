<script setup lang="ts">
useHead({ title: "API — ClearCut for developers" });

const tab = ref<"curl" | "node" | "python">("curl");

const snippets = {
  curl: `curl -X POST https://api.clearcut.dev/v1/remove \\
  -H "Authorization: Bearer $CLEARCUT_KEY" \\
  -F "image=@product.jpg" \\
  -o cutout.png`,
  node: `import { ClearCut } from "@clearcut/sdk";

const cc = new ClearCut(process.env.CLEARCUT_KEY);

const cutout = await cc.remove({
  image: fs.createReadStream("product.jpg"),
  format: "png",        // png | webp
  size: "full",         // full | preview
});

await cutout.toFile("cutout.png");`,
  python: `from clearcut import ClearCut

cc = ClearCut(api_key=os.environ["CLEARCUT_KEY"])

cutout = cc.remove(
    image=open("product.jpg", "rb"),
    format="png",   # png | webp
    size="full",    # full | preview
)
cutout.save("cutout.png")`,
};

const endpoints = [
  { method: "POST", path: "/v1/remove", desc: "Remove the background from a single image." },
  { method: "POST", path: "/v1/remove/batch", desc: "Queue up to 100 images, returns a job id." },
  { method: "GET",  path: "/v1/jobs/:id", desc: "Poll a batch job's status and results." },
  { method: "GET",  path: "/v1/account", desc: "Remaining quota and current plan." },
];

const copied = ref(false);
function copy() {
  navigator.clipboard?.writeText(snippets[tab.value]);
  copied.value = true;
  setTimeout(() => (copied.value = false), 1400);
}
</script>

<template>
  <main class="wrap">
    <section class="head">
      <p class="eyebrow">Developers</p>
      <h1 class="h2">One endpoint.<br />Zero background.</h1>
      <p class="lead">Drop ClearCut into your pipeline with a single POST. Same on-device engine as the app — now scriptable, batchable, and fast.</p>
      <div class="cta-row">
        <a href="#" class="btn solid">Get an API key</a>
        <NuxtLink to="/pricing" class="btn ghost">See API pricing</NuxtLink>
      </div>
    </section>

    <section class="code-block">
      <div class="tabs">
        <button :class="{ on: tab === 'curl' }" @click="tab = 'curl'">cURL</button>
        <button :class="{ on: tab === 'node' }" @click="tab = 'node'">Node</button>
        <button :class="{ on: tab === 'python' }" @click="tab = 'python'">Python</button>
        <button class="copy" @click="copy">{{ copied ? "Copied ✓" : "Copy" }}</button>
      </div>
      <pre><code>{{ snippets[tab] }}</code></pre>
    </section>

    <section class="feats">
      <div class="feat">
        <span class="num">01</span>
        <h3 class="h3">~800ms median</h3>
        <p>Warm model, persistent session. No cold-start tax on every call.</p>
      </div>
      <div class="feat">
        <span class="num">02</span>
        <h3 class="h3">Batch &amp; webhooks</h3>
        <p>Push 100 images, get a job id, receive a callback when the set is done.</p>
      </div>
      <div class="feat">
        <span class="num">03</span>
        <h3 class="h3">Private by default</h3>
        <p>Images processed on our own hardware and deleted on response. No training on your data.</p>
      </div>
    </section>

    <section class="ref">
      <h2 class="h2 ref-h">Endpoints.</h2>
      <div class="table">
        <div v-for="e in endpoints" :key="e.path" class="endpoint">
          <span class="verb" :class="e.method.toLowerCase()">{{ e.method }}</span>
          <code class="path">{{ e.path }}</code>
          <span class="desc">{{ e.desc }}</span>
        </div>
      </div>
      <p class="note">Base URL <code>https://api.clearcut.dev</code> · authenticate with a bearer key · rate limits scale with your plan.</p>
    </section>
  </main>
</template>

<style scoped>
.head { padding: var(--lg) 0 var(--md); }
.head .h2 { margin: var(--sm) 0; }
.cta-row { display: flex; gap: var(--sm); flex-wrap: wrap; margin-top: var(--md); }

.code-block { background: var(--ink); border-radius: 20px; overflow: hidden; margin-bottom: var(--xl); box-shadow: 0 30px 60px -30px oklch(0.2 0.05 50 / 0.5); }
.tabs { display: flex; gap: 4px; padding: 12px 12px 0; align-items: center; }
.tabs button { background: transparent; border: none; color: oklch(0.78 0.03 60); font-family: "Sora", sans-serif; font-weight: 600; padding: 10px 16px; border-radius: 10px 10px 0 0; cursor: pointer; font-size: 0.92rem; }
.tabs button.on { background: oklch(0.28 0.03 50); color: var(--paper); }
.tabs .copy { margin-left: auto; border-radius: 999px; background: var(--accent); color: var(--paper); padding: 8px 16px; }
pre { margin: 0; padding: var(--md); overflow-x: auto; }
code { font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
pre code { color: oklch(0.92 0.02 90); font-size: 0.92rem; line-height: 1.7; }

.feats { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: var(--md); padding-bottom: var(--xl); }
.feat { background: var(--bg-2); border-radius: 18px; padding: var(--md); }
.num { font-family: "Unbounded", sans-serif; font-weight: 900; color: var(--accent); font-size: 0.9rem; }
.feat .h3 { margin: 8px 0 6px; }
.feat p { font-weight: 500; max-width: 34ch; }

.ref { padding-bottom: var(--xl); }
.ref-h { margin-bottom: var(--md); }
.table { display: flex; flex-direction: column; border-radius: 16px; overflow: hidden; border: 1.5px solid var(--line); }
.endpoint { display: grid; grid-template-columns: 80px 220px 1fr; gap: var(--md); align-items: center; padding: 16px 20px; background: var(--bg-2); border-top: 1px solid var(--line); }
.endpoint:first-child { border-top: none; }
.verb { font-family: ui-monospace, monospace; font-weight: 700; font-size: 0.78rem; text-align: center; padding: 4px 0; border-radius: 6px; background: var(--ink); color: var(--paper); }
.verb.get { background: var(--accent); }
.path { font-weight: 600; }
.desc { font-weight: 500; opacity: 0.85; }
.note { margin-top: var(--md); font-weight: 500; opacity: 0.85; }
.note code, .path { font-family: ui-monospace, monospace; }

@media (max-width: 680px) {
  .endpoint { grid-template-columns: 64px 1fr; }
  .endpoint .desc { grid-column: 1 / -1; }
}
</style>

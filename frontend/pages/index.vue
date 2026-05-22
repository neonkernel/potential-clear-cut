<script setup lang="ts">
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

type Stage = "idle" | "loading" | "done" | "error";

const stage = ref<Stage>("idle");
const originalUrl = ref<string | null>(null);
const resultUrl = ref<string | null>(null);
const errorMsg = ref<string>("");
const dragging = ref(false);
const fileName = ref("");
const elapsed = ref<number | null>(null);

const currentFile = ref<File | null>(null);
const unlocked = ref(false);
const unlocking = ref(false);
const fullUrl = ref<string | null>(null);

const fileInput = ref<HTMLInputElement | null>(null);

function pick() {
  fileInput.value?.click();
}

function revoke() {
  if (originalUrl.value) URL.revokeObjectURL(originalUrl.value);
  if (resultUrl.value) URL.revokeObjectURL(resultUrl.value);
  if (fullUrl.value) URL.revokeObjectURL(fullUrl.value);
}

function startOver() {
  revoke();
  originalUrl.value = null;
  resultUrl.value = null;
  fullUrl.value = null;
  currentFile.value = null;
  unlocked.value = false;
  unlocking.value = false;
  errorMsg.value = "";
  fileName.value = "";
  elapsed.value = null;
  stage.value = "idle";
  split.value = 50;
}

async function handleFile(file: File) {
  if (!file.type.startsWith("image/")) {
    errorMsg.value = "That's not an image — try a PNG, JPG, or WebP.";
    stage.value = "error";
    return;
  }
  revoke();
  fileName.value = file.name;
  currentFile.value = file;
  unlocked.value = false;
  fullUrl.value = null;
  originalUrl.value = URL.createObjectURL(file);
  resultUrl.value = null;
  errorMsg.value = "";
  stage.value = "loading";
  split.value = 50;

  const t0 = performance.now();
  try {
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${apiBase}/api/remove-bg`, { method: "POST", body: form });
    if (!res.ok) {
      const detail = await res.text().catch(() => "");
      throw new Error(detail || `The server returned ${res.status}.`);
    }
    const blob = await res.blob();
    resultUrl.value = URL.createObjectURL(blob);
    elapsed.value = (performance.now() - t0) / 1000;
    stage.value = "done";
  } catch (e: any) {
    errorMsg.value =
      e?.message?.includes("fetch")
        ? "Couldn't reach the engine. Is the backend running on :8080?"
        : e?.message ?? "Something went wrong.";
    stage.value = "error";
  }
}

async function unlockFull() {
  if (!currentFile.value || unlocking.value) return;
  unlocking.value = true;
  errorMsg.value = "";
  try {
    // 1) Payment (stubbed) — returns an unlock token.
    const co = await fetch(`${apiBase}/api/checkout`, { method: "POST" });
    if (!co.ok) throw new Error("Checkout failed.");
    const { token } = await co.json();

    // 2) Re-request the cut-out at full resolution with the token.
    const form = new FormData();
    form.append("file", currentFile.value);
    const res = await fetch(
      `${apiBase}/api/remove-bg?tier=full&token=${encodeURIComponent(token)}`,
      { method: "POST", body: form }
    );
    if (!res.ok) throw new Error(`Unlock failed (${res.status}).`);
    const blob = await res.blob();

    if (fullUrl.value) URL.revokeObjectURL(fullUrl.value);
    fullUrl.value = URL.createObjectURL(blob);
    unlocked.value = true; // upgrades the on-screen preview to full-res

    // Auto-download the full-quality PNG.
    const a = document.createElement("a");
    a.href = fullUrl.value;
    a.download = "clearcut-full.png";
    a.click();
  } catch (e: any) {
    errorMsg.value = e?.message ?? "Couldn't unlock full quality.";
  } finally {
    unlocking.value = false;
  }
}

function onInput(e: Event) {
  const f = (e.target as HTMLInputElement).files?.[0];
  if (f) handleFile(f);
}
function onDrop(e: DragEvent) {
  dragging.value = false;
  const f = e.dataTransfer?.files?.[0];
  if (f) handleFile(f);
}

/* paste an image from the clipboard (Ctrl/⌘ + V) */
const pasteHint = ref("Ctrl + V");
function onPaste(e: ClipboardEvent) {
  const items = e.clipboardData?.items;
  if (!items) return;
  for (const item of items) {
    if (item.type.startsWith("image/")) {
      const file = item.getAsFile();
      if (file) {
        e.preventDefault();
        handleFile(file);
        break;
      }
    }
  }
}
/* simulated right-click menu on the paste area */
const ctxOpen = ref(false);
const ctxX = ref(0);
const ctxY = ref(0);

function openCtx(e: MouseEvent) {
  e.preventDefault();
  // Keep the menu inside the viewport.
  ctxX.value = Math.min(e.clientX, window.innerWidth - 220);
  ctxY.value = Math.min(e.clientY, window.innerHeight - 120);
  ctxOpen.value = true;
}
function closeCtx() {
  ctxOpen.value = false;
}

async function pasteFromMenu() {
  closeCtx();
  try {
    if (!navigator.clipboard?.read) {
      throw new Error(`Your browser can't read the clipboard here — press ${pasteHint.value} instead.`);
    }
    const items = await navigator.clipboard.read();
    for (const item of items) {
      const type = item.types.find((t) => t.startsWith("image/"));
      if (type) {
        const blob = await item.getType(type);
        handleFile(new File([blob], "pasted.png", { type }));
        return;
      }
    }
    errorMsg.value = "No image on your clipboard — copy an image first.";
    stage.value = "error";
  } catch (err: any) {
    errorMsg.value =
      err?.name === "NotAllowedError"
        ? `Clipboard access was blocked — allow it, or just press ${pasteHint.value}.`
        : err?.message ?? "Couldn't read the clipboard.";
    stage.value = "error";
  }
}

function onEsc(e: KeyboardEvent) {
  if (e.key === "Escape") closeCtx();
}

onMounted(() => {
  window.addEventListener("paste", onPaste);
  window.addEventListener("click", closeCtx);
  window.addEventListener("scroll", closeCtx, true);
  window.addEventListener("keydown", onEsc);
  if (/Mac|iPhone|iPad/i.test(navigator.platform || navigator.userAgent)) {
    pasteHint.value = "⌘ + V";
  }
});
onBeforeUnmount(() => {
  window.removeEventListener("paste", onPaste);
  window.removeEventListener("click", closeCtx);
  window.removeEventListener("scroll", closeCtx, true);
  window.removeEventListener("keydown", onEsc);
});

/* draggable before/after slider */
const split = ref(50);
const compareEl = ref<HTMLElement | null>(null);
let isDown = false;

function setSplit(clientX: number) {
  const el = compareEl.value;
  if (!el) return;
  const r = el.getBoundingClientRect();
  let pct = ((clientX - r.left) / r.width) * 100;
  split.value = Math.max(2, Math.min(98, pct));
}
function onPointerDown(e: PointerEvent) {
  isDown = true;
  setSplit(e.clientX);
  (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
}
function onPointerMove(e: PointerEvent) {
  if (isDown) setSplit(e.clientX);
}
function onPointerUp() {
  isDown = false;
}
function onKey(e: KeyboardEvent) {
  if (e.key === "ArrowLeft") split.value = Math.max(2, split.value - 4);
  if (e.key === "ArrowRight") split.value = Math.min(98, split.value + 4);
}

onBeforeUnmount(revoke);
</script>

<template>
  <main class="wrap page">
      <section class="hero">
        <h1>
          <span>Drop it.</span><span class="o">Cut it.</span><span>Done.</span>
        </h1>
        <div class="sub">
          <p class="lede">
            The boldest background remover on the planet. On-device, unlimited,
            and zero per-image cost.
          </p>
          <div class="badges">
            <span class="tagb">⚡ ~1s per image</span>
            <span class="tagb">∞ Unlimited</span>
            <span class="tagb">🔒 On-device</span>
          </div>
        </div>
      </section>

      <!-- IDLE: dropzone -->
      <section
        v-if="stage === 'idle'"
        class="dropzone"
        :class="{ dragging }"
        role="button"
        tabindex="0"
        @click="pick"
        @keydown.enter="pick"
        @keydown.space.prevent="pick"
        @dragover.prevent="dragging = true"
        @dragleave.prevent="dragging = false"
        @drop.prevent="onDrop"
        @contextmenu="openCtx"
      >
        <div class="dz-inner">
          <div class="dz-mark">⇪</div>
          <p class="dz-title">Drag, click, or paste an image</p>
          <p class="dz-hint">
            PNG · JPG · WebP — up to 10&nbsp;MB
            <span class="kbd-hint">or press <kbd>{{ pasteHint }}</kbd></span>
          </p>
        </div>
      </section>

      <!-- LOADING -->
      <section v-else-if="stage === 'loading'" class="stage loadingbox">
        <div class="orig" :style="{ backgroundImage: `url(${originalUrl})` }"></div>
        <div class="scan"></div>
        <div class="loadlabel"><span class="spin">◐</span> Lifting the subject…</div>
      </section>

      <!-- ERROR -->
      <section v-else-if="stage === 'error'" class="stage errorbox">
        <p class="err-title">Couldn't cut that one.</p>
        <p class="err-msg">{{ errorMsg }}</p>
        <button class="btn solid" @click="startOver">Try another image</button>
      </section>

      <!-- DONE: draggable compare -->
      <section v-else class="result">
        <div
          ref="compareEl"
          class="compare"
          tabindex="0"
          aria-label="Drag to compare original and cut-out"
          @pointerdown="onPointerDown"
          @pointermove="onPointerMove"
          @pointerup="onPointerUp"
          @keydown="onKey"
        >
          <span class="badge l">Original</span>
          <img class="layer" :src="originalUrl!" alt="original" draggable="false" />
          <div class="layer checker" :style="{ clipPath: `inset(0 0 0 ${split}%)` }">
            <img
              :src="unlocked && fullUrl ? fullUrl : resultUrl!"
              :class="{ pixelated: !unlocked }"
              alt="background removed"
              draggable="false"
            />
          </div>
          <span class="badge r">{{ unlocked ? "Full quality" : "Preview · 144p" }}</span>
          <div class="handle" :style="{ left: split + '%' }">
            <div class="knob">⇆</div>
          </div>
        </div>

        <div class="resbar">
          <span class="resmeta">
            {{ fileName }}
            <template v-if="elapsed"> · cut in {{ elapsed.toFixed(1) }}s</template>
          </span>
          <div class="resactions">
            <button class="btn ghost" @click="startOver">New image</button>

            <template v-if="!unlocked">
              <a class="btn ghost" :href="resultUrl!" download="clearcut-preview.png">
                Download 144p
              </a>
              <button class="btn solid" :disabled="unlocking" @click="unlockFull">
                <span v-if="unlocking" class="spin">◐</span>
                <span v-else>Unlock full quality</span>
                <span class="price">$2</span>
              </button>
            </template>

            <a v-else class="btn solid" :href="fullUrl!" download="clearcut-full.png">
              ✓ Download full PNG
            </a>
          </div>
        </div>

        <p class="qnote">
          <template v-if="!unlocked">
            Free downloads are capped at <strong>144p</strong>. Unlock once to get the
            crisp, full-resolution cut-out — and it sharpens right here too.
          </template>
          <template v-else>
            Unlocked — the preview above is now full resolution. Your PNG is downloading.
          </template>
        </p>
      </section>

      <input ref="fileInput" type="file" accept="image/*" hidden @change="onInput" />

      <!-- simulated context menu -->
      <div
        v-if="ctxOpen"
        class="ctx"
        :style="{ left: ctxX + 'px', top: ctxY + 'px' }"
        @click.stop
      >
        <button class="ctx-item" @click="pasteFromMenu">
          <span class="ctx-ico">📋</span> Paste image
          <span class="ctx-kbd">{{ pasteHint }}</span>
        </button>
        <button class="ctx-item" @click="closeCtx(); pick()">
          <span class="ctx-ico">⇪</span> Browse files…
        </button>
      </div>
  </main>
</template>

<style scoped>
.page { padding-top: var(--sm); }

.hero { padding: var(--lg) 0 var(--md); }
h1 { font-family: "Unbounded", sans-serif; font-weight: 900; text-transform: uppercase; font-size: clamp(3.2rem, 11vw, 8.5rem); line-height: 0.82; letter-spacing: -0.05em; }
h1 span { display: block; }
h1 .o { color: var(--paper); }
.sub { display: flex; justify-content: space-between; align-items: flex-end; gap: var(--md); flex-wrap: wrap; margin-top: var(--md); }
.lede { font-size: 1.18rem; font-weight: 500; max-width: 36ch; }
.badges { display: flex; gap: var(--sm); flex-wrap: wrap; }

/* dropzone */
.dropzone { margin: var(--lg) 0 var(--xl); border: 2.5px dashed oklch(0.4 0.08 52); border-radius: 24px; background: oklch(0.76 0.13 54); cursor: pointer; transition: background 0.2s, border-color 0.2s, transform 0.2s; }
.dropzone:hover, .dropzone:focus-visible { background: oklch(0.79 0.13 56); outline: none; }
.dropzone.dragging { border-color: var(--ink); background: oklch(0.82 0.12 58); transform: scale(1.005); }
.dz-inner { display: grid; place-items: center; gap: 8px; padding: clamp(40px, 8vw, 96px) var(--md); text-align: center; }
.dz-mark { font-size: 3rem; line-height: 1; }
.dz-title { font-family: "Unbounded", sans-serif; font-weight: 700; font-size: clamp(1.1rem, 2.5vw, 1.6rem); }
.dz-hint { font-weight: 500; opacity: 0.85; }
.kbd-hint { display: block; margin-top: 6px; }
.dz-hint kbd { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.82rem; font-weight: 700; background: var(--ink); color: var(--paper); padding: 3px 9px; border-radius: 7px; }

/* simulated context menu */
.ctx { position: fixed; z-index: 50; min-width: 210px; background: var(--paper); border: 1.5px solid var(--ink); border-radius: 12px; padding: 6px; box-shadow: 0 16px 40px -12px oklch(0.2 0.05 50 / 0.45); animation: ctxin 0.12s ease-out; }
@keyframes ctxin { from { opacity: 0; transform: scale(0.96); } to { opacity: 1; transform: scale(1); } }
.ctx-item { width: 100%; display: flex; align-items: center; gap: 10px; background: transparent; border: none; cursor: pointer; padding: 10px 12px; border-radius: 8px; font-family: "Sora", sans-serif; font-weight: 600; font-size: 0.95rem; color: var(--ink); text-align: left; }
.ctx-item:hover { background: var(--bg-2); }
.ctx-ico { font-size: 1rem; }
.ctx-kbd { margin-left: auto; font-family: ui-monospace, monospace; font-size: 0.74rem; font-weight: 700; background: var(--ink); color: var(--paper); padding: 2px 7px; border-radius: 6px; }
@media (prefers-reduced-motion: reduce) { .ctx { animation: none; } }

/* shared stage box */
.stage { margin: var(--lg) 0 var(--xl); border-radius: 24px; aspect-ratio: 16/9; position: relative; overflow: hidden; box-shadow: 0 30px 60px -30px oklch(0.2 0.05 50 / 0.55); }

/* loading */
.loadingbox { background: var(--ink); }
.orig { position: absolute; inset: 0; background-size: contain; background-repeat: no-repeat; background-position: center; opacity: 0.5; }
.scan { position: absolute; left: 0; right: 0; height: 36%; background: linear-gradient(180deg, transparent, oklch(0.98 0.01 80 / 0.35), transparent); animation: sweep 1.3s ease-in-out infinite; }
@keyframes sweep { 0% { top: -36%; } 100% { top: 100%; } }
.loadlabel { position: absolute; bottom: 18px; left: 18px; color: var(--paper); font-weight: 600; display: flex; align-items: center; gap: 10px; }

/* error */
.errorbox { aspect-ratio: auto; background: oklch(0.78 0.12 52); display: grid; place-items: center; gap: 12px; padding: var(--xl) var(--md); text-align: center; }
.err-title { font-family: "Unbounded", sans-serif; font-weight: 700; font-size: 1.5rem; }
.err-msg { max-width: 46ch; font-weight: 500; }

/* result compare */
.result { margin: var(--lg) 0 var(--xl); }
.compare { position: relative; border-radius: 24px; overflow: hidden; aspect-ratio: 16/9; user-select: none; touch-action: none; cursor: ew-resize; box-shadow: 0 30px 60px -30px oklch(0.2 0.05 50 / 0.55); background: var(--ink); }
.compare:focus-visible { outline: 3px solid var(--paper); outline-offset: 3px; }
.layer { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
.checker { background-color: var(--paper);
  background-image:
    linear-gradient(45deg, oklch(0.9 0.02 80) 25%, transparent 25%),
    linear-gradient(-45deg, oklch(0.9 0.02 80) 25%, transparent 25%),
    linear-gradient(45deg, transparent 75%, oklch(0.9 0.02 80) 75%),
    linear-gradient(-45deg, transparent 75%, oklch(0.9 0.02 80) 75%);
  background-size: 26px 26px; background-position: 0 0, 0 13px, 13px -13px, -13px 0; }
.checker img { width: 100%; height: 100%; object-fit: contain; }
.badge { position: absolute; top: 16px; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; padding: 6px 12px; border-radius: 999px; z-index: 2; }
.badge.l { left: 16px; background: var(--ink); color: var(--paper); }
.badge.r { right: 16px; background: var(--accent); color: var(--paper); }
.handle { position: absolute; top: 0; bottom: 0; width: 3px; background: var(--paper); transform: translateX(-50%); z-index: 3; pointer-events: none; }
.knob { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 46px; height: 46px; border-radius: 50%; background: var(--paper); color: var(--ink); display: grid; place-items: center; font-weight: 700; box-shadow: 0 6px 16px oklch(0 0 0 / 0.3); }

.checker img.pixelated { image-rendering: pixelated; }
.resbar { display: flex; justify-content: space-between; align-items: center; gap: var(--md); flex-wrap: wrap; margin-top: var(--md); }
.resmeta { font-weight: 600; }
.resactions { display: flex; gap: var(--sm); flex-wrap: wrap; }
.price { background: var(--accent); color: var(--paper); font-weight: 700; font-size: 0.8rem; padding: 2px 9px; border-radius: 999px; }
.btn:disabled { opacity: 0.7; cursor: progress; }
.qnote { margin-top: var(--sm); font-size: 0.92rem; font-weight: 500; max-width: 60ch; opacity: 0.85; }

@media (max-width: 760px) {
  .sub { flex-direction: column; align-items: flex-start; }
  .stage, .compare { aspect-ratio: 4/5; }
}
@media (prefers-reduced-motion: reduce) {
  .scan { animation: none; }
}
</style>

export default defineNuxtConfig({
  devtools: { enabled: true },
  css: ["~/assets/css/main.css"],
  runtimeConfig: {
    public: {
      // Override with NUXT_PUBLIC_API_BASE in production.
      apiBase: "http://localhost:8080",
    },
  },
  app: {
    head: {
      title: "ClearCut — instant background remover",
      meta: [
        { name: "viewport", content: "width=device-width, initial-scale=1" },
        { name: "description", content: "Drop it. Cut it. Done. On-device background removal with zero per-image cost." },
      ],
      link: [
        { rel: "preconnect", href: "https://fonts.googleapis.com" },
        { rel: "preconnect", href: "https://fonts.gstatic.com", crossorigin: "" },
        {
          rel: "stylesheet",
          href: "https://fonts.googleapis.com/css2?family=Unbounded:wght@600;700;900&family=Sora:wght@400;500;600&display=swap",
        },
      ],
    },
  },
});

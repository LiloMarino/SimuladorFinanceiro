type Configuration = Parameters<typeof import("@scalar/api-reference").createApiReference>[1];

export function referenceConfig(content: object, dark: boolean): Configuration {
  return {
    content,
    theme: "none" as const,
    layout: "modern" as const,
    localization: { locale: "pt" as const },
    // Tudo sai do próprio site: sem fonte, proxy, telemetria ou agente de fora
    withDefaultFonts: false,
    telemetry: false,
    agent: { disabled: true },
    showDeveloperTools: "never" as const,
    // O endereço do jogo no computador de quem joga
    servers: [{ url: "http://localhost:8000" }],
    // O site publicado não alcança o servidor de quem lê
    hideTestRequestButton: true,
    hideClientButton: true,
    hideDarkModeToggle: true,
    hideModels: true,
    hideSearch: true,
    forceDarkModeState: dark ? ("dark" as const) : ("light" as const),
    documentDownloadType: "json" as const,
    defaultHttpClient: { targetKey: "shell" as const, clientKey: "curl" as const },
    hiddenClients: {
      shell: ["wget", "httpie"],
      python: ["httpx_async", "httpx_sync", "python3", "aiohttp"],
      js: ["axios", "ofetch", "jquery", "xhr"],
      node: true,
      ruby: true,
      php: true,
      c: true,
      clojure: true,
      csharp: true,
      dart: true,
      fsharp: true,
      go: true,
      http: true,
      java: true,
      kotlin: true,
      objc: true,
      ocaml: true,
      powershell: true,
      r: true,
      rust: true,
      swift: true,
    },
  };
}

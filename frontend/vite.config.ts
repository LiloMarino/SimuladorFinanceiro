/// <reference types="vitest/config" />
import { existsSync, readFileSync } from "node:fs";
import path from "path";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { parse } from "smol-toml";
import { defineConfig } from "vite";

const DEFAULT_BACKEND_PORT = 8000;

// O proxy segue a porta de [server] port do config.toml da raiz,
// com 8000 (padrão do backend) quando o arquivo não existe.
function readBackendPort(): number {
  const configPath = path.resolve(import.meta.dirname, "../config.toml");
  if (!existsSync(configPath)) return DEFAULT_BACKEND_PORT;

  const server = parse(readFileSync(configPath, "utf-8")).server;
  const port = typeof server === "object" && "port" in server ? server.port : undefined;
  return typeof port === "number" ? port : DEFAULT_BACKEND_PORT;
}

const backendUrl = `http://localhost:${readBackendPort()}`;

// Os links para a documentação levam a versão do jogo e as versões congeladas dela,
// gravadas no build. O versions.json nasce na primeira versão congelada.
function readGameVersion(): string {
  const pyprojectPath = path.resolve(import.meta.dirname, "../pyproject.toml");
  const { project } = parse(readFileSync(pyprojectPath, "utf-8")) as { project: { version: string } };
  return project.version;
}

function readDocsVersions(): string[] {
  const versionsPath = path.resolve(import.meta.dirname, "../docs/versions.json");
  return existsSync(versionsPath) ? (JSON.parse(readFileSync(versionsPath, "utf-8")) as string[]) : [];
}

export default defineConfig({
  plugins: [react(), tailwindcss()],
  define: {
    __GAME_VERSION__: JSON.stringify(readGameVersion()),
    __DOCS_VERSIONS__: JSON.stringify(readDocsVersions()),
  },
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "."),
    },
  },
  test: {
    // Os arquivos de teste dividem o worker: quem troca um global ou espiona um
    // módulo desfaz a troca no próprio arquivo.
    isolate: false,
    setupFiles: ["./test/setup.ts"],
  },
  build: {
    outDir: path.resolve(import.meta.dirname, "../backend/static"),
    emptyOutDir: true,
  },
  server: {
    forwardConsole: { unhandledErrors: true, logLevels: ["error", "warn"] },
    proxy: {
      "/api": backendUrl,
      "/socket.io": {
        target: backendUrl,
        ws: true,
        // O Socket.IO compara a origem da página com o Host: os dois chegam com o endereço do Vite
        changeOrigin: false,
      },
    },
  },
});

import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import type { PrismTheme } from "prism-react-renderer";
import type { Config } from "@docusaurus/types";
import type * as Preset from "@docusaurus/preset-classic";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

const organizationName = "LiloMarino";
const projectName = "SimuladorFinanceiro";
const baseUrl = `/${projectName}/`;

const readJson = (file: string) => JSON.parse(readFileSync(path.join(__dirname, file), "utf-8"));

// Versões congeladas da documentação, da mais nova para a mais antiga; o arquivo nasce na primeira.
const docsVersions: string[] = existsSync(path.join(__dirname, "versions.json")) ? readJson("versions.json") : [];
const lastVersion = docsVersions.at(0);
// O openapi.json leva a versão do jogo, a mesma do pyproject.toml
const [gameMajor, gameMinor] = (readJson("openapi.json").info.version as string).split(".").map(Number);
const [docsMajor, docsMinor] = (lastVersion ?? "").split(".").map(Number);
const docsBehindGame =
  lastVersion !== undefined && (gameMajor > docsMajor || (gameMajor === docsMajor && gameMinor > docsMinor));

// O bloco de código é escuro nos dois modos; cada cor passa de 4,5:1 de contraste sobre o fundo
const codeTheme = (backgroundColor: string): PrismTheme => ({
  plain: { color: "#dfe6f3", backgroundColor },
  styles: [
    { types: ["comment", "prolog", "doctype", "cdata"], style: { color: "#97a3ba" } },
    { types: ["string", "char", "attr-value", "inserted"], style: { color: "#8fd6b8" } },
    { types: ["keyword", "tag", "selector", "builtin", "class-name", "function"], style: { color: "#9db9ff" } },
    { types: ["number", "boolean", "constant", "symbol"], style: { color: "#efbb62" } },
    { types: ["deleted"], style: { color: "#ff9d92" } },
  ],
});

const config: Config = {
  title: "Simulador Financeiro",
  tagline: "Documentação oficial do projeto",
  favicon: "img/favicon.ico",
  url: "https://lilomarino.github.io",

  future: {
    v4: true,
  },

  baseUrl,
  organizationName,
  trailingSlash: false,
  projectName,
  deploymentBranch: "gh-pages",
  onBrokenLinks: "throw",
  onBrokenAnchors: "throw",

  i18n: {
    defaultLocale: "pt-BR",
    locales: ["pt-BR"],
  },

  markdown: {
    mermaid: true,
  },

  themes: [
    "@docusaurus/theme-mermaid",
    [
      "@easyops-cn/docusaurus-search-local",
      {
        hashed: true,
        language: ["pt"],
        docsRouteBasePath: "/",
        indexBlog: false,
        indexPages: false,
      },
    ],
  ],

  presets: [
    [
      "classic",
      {
        docs: {
          sidebarPath: "./sidebars.ts",
          editUrl: `https://github.com/${organizationName}/${projectName}/tree/main/docs/`,
          routeBasePath: "/",
          versions: { current: { label: "Próxima" } },
          // Fórmulas em LaTeX entre $$...$$, na linha ou em bloco: o $ sozinho é o de "R$"
          remarkPlugins: [[remarkMath, { singleDollarTextMath: false }]],
          rehypePlugins: [rehypeKatex],
        },
        theme: {
          customCss: "./src/css/custom.css",
        },
      } satisfies Preset.Options,
    ],
  ],

  plugins: [
    [
      "@docusaurus/plugin-client-redirects",
      {
        // Caminhos que o executável já distribuído e links de fora ainda usam levam à página que tem o conteúdo.
        redirects: [
          { from: "/intro", to: "/" },
          { from: "/api/simulador-financeiro", to: "/api" },
          { from: "/tour", to: "/primeiros-passos/primeira-partida" },
          { from: "/como-usar/instalacao", to: "/primeiros-passos/instalacao" },
          { from: "/como-usar/futuro-gerado", to: "/como-funciona/futuro-gerado" },
          { from: "/como-usar/importacao-ativos", to: "/como-usar/central-de-dados" },
          { from: "/como-usar/novidades", to: "/novidades" },
          { from: "/como-usar/investimentos/renda-variavel", to: "/como-usar/renda-variavel" },
          { from: "/como-usar/investimentos/renda-fixa", to: "/como-usar/renda-fixa" },
          { from: "/como-usar/investimentos/analise-tecnica", to: "/referencia/indicadores-tecnicos" },
          { from: "/desenvolvimento/async-vs-sync", to: "/desenvolvimento/notas-internas/async-vs-sync" },
          { from: "/desenvolvimento/investigando-lentidao", to: "/desenvolvimento/notas-internas/investigando-lentidao" },
          { from: "/desenvolvimento/cotacoes-em-lote", to: "/desenvolvimento/notas-internas/cotacoes-em-lote" },
          { from: "/desenvolvimento/ordenacao-tabelas", to: "/desenvolvimento/notas-internas/ordenacao-tabelas" },
          { from: "/desenvolvimento/pausa-e-negociacao", to: "/desenvolvimento/notas-internas/pausa-e-negociacao" },
          { from: "/desenvolvimento/calibrando-profissoes", to: "/desenvolvimento/notas-internas/calibrando-profissoes" },
          { from: "/desenvolvimento/dados-derivados", to: "/desenvolvimento/notas-internas/dados-derivados" },
        ],
        // O executável grava o link em /X.Y/caminho, que vale para sempre: a última versão
        // congelada mora na raiz até a seguinte sair, e o endereço com o número leva até lá.
        createRedirects: (routePath: string) => {
          const isOtherVersion = ["next", ...docsVersions.slice(1)].some(
            (version) => routePath === `/${version}` || routePath.startsWith(`/${version}/`),
          );
          if (!lastVersion || isOtherVersion) return undefined;
          return routePath === "/" ? `/${lastVersion}` : `/${lastVersion}${routePath}`;
        },
      },
    ],
  ],

  themeConfig: {
    image: "img/social-card.png",

    announcementBar: docsBehindGame
      ? {
          id: "docs-behind-game",
          // As Novidades da versão congelada param nela: as da próxima é que contam a versão do jogo
          content: `O jogo está na ${gameMajor}.${gameMinor}; esta documentação cobre até a ${lastVersion}. O que mudou está nas <a href="${baseUrl}next/novidades">Novidades</a>.`,
          isCloseable: false,
        }
      : undefined,

    colorMode: {
      respectPrefersColorScheme: true,
    },

    navbar: {
      title: "Simulador Financeiro",
      logo: {
        alt: "Simulador Financeiro Logo",
        src: "img/logo.svg",
      },
      items: [
        {
          type: "docSidebar",
          sidebarId: "tutorialSidebar",
          position: "left",
          label: "Documentação",
        },
        { to: "/api", label: "API", position: "left" },
        { to: "/novidades", label: "Novidades", position: "left" },
        ...(lastVersion ? [{ type: "docsVersionDropdown", position: "right" as const }] : []),
        { type: "search", position: "right" },
        {
          href: `https://github.com/${organizationName}/${projectName}`,
          position: "right",
          className: "navbar-github",
          "aria-label": "GitHub",
        },
      ],
    },

    footer: {
      links: [
        { label: "Primeiros passos", to: "/primeiros-passos/instalacao" },
        { label: "Desenvolvimento", to: "/desenvolvimento/intro-dev" },
        { label: "GitHub", href: `https://github.com/${organizationName}/${projectName}` },
      ],
      copyright: `© ${new Date().getFullYear()} Simulador Financeiro, licença GPL v3`,
    },

    prism: {
      theme: codeTheme("#0f1729"),
      darkTheme: codeTheme("#0a1120"),
    },
  } satisfies Preset.ThemeConfig,
};

export default config;

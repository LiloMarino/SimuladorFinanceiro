import { themes as prismThemes } from "prism-react-renderer";
import type { Config } from "@docusaurus/types";
import type * as Preset from "@docusaurus/preset-classic";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

const organizationName = "LiloMarino";
const projectName = "SimuladorFinanceiro";

const config: Config = {
  title: "Simulador Financeiro",
  tagline: "Documentação oficial do projeto",
  favicon: "img/favicon.ico",
  url: "https://lilomarino.github.io",

  future: {
    v4: true,
  },

  baseUrl: `/${projectName}/`,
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

  themes: ["@docusaurus/theme-mermaid", "docusaurus-theme-openapi-docs"],

  presets: [
    [
      "classic",
      {
        docs: {
          sidebarPath: "./sidebars.ts",
          editUrl: `https://github.com/${organizationName}/${projectName}/tree/main/docs/`,
          routeBasePath: "/",
          docItemComponent: "@theme/ApiItem",
          // Fórmulas em LaTeX entre $$...$$, na linha ou em bloco: o $ sozinho é o de "R$"
          remarkPlugins: [[remarkMath, { singleDollarTextMath: false }]],
          rehypePlugins: [rehypeKatex],
        },
        pages: false,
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
      },
    ],
    [
      "docusaurus-plugin-openapi-docs",
      {
        id: "api",
        docsPluginId: "classic",
        config: {
          api: {
            specPath: "openapi.json",
            outputDir: "docs/api",
            sidebarOptions: {
              groupPathsBy: "tag",
              categoryLinkSource: "tag",
            },
          },
        },
      },
    ],
  ],

  themeConfig: {
    image: "img/social-card.png",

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
        {
          type: "docSidebar",
          sidebarId: "apisidebar",
          position: "left",
          label: "API",
        },
        { to: "/novidades", label: "Novidades", position: "left" },
        {
          href: `https://github.com/${organizationName}/${projectName}`,
          label: "GitHub",
          position: "right",
        },
      ],
    },

    footer: {
      style: "dark",
      links: [
        {
          title: "Documentação",
          items: [
            { label: "Início", to: "/" },
            { label: "Primeiros passos", to: "/primeiros-passos/instalacao" },
            { label: "Como usar", to: "/como-usar/lobby" },
            { label: "Desenvolvimento", to: "/desenvolvimento/intro-dev" },
          ],
        },
        {
          title: "Projeto",
          items: [
            {
              label: "GitHub",
              href: `https://github.com/${organizationName}/${projectName}`,
            },
          ],
        },
      ],
      copyright: `© ${new Date().getFullYear()} Simulador Financeiro`,
    },

    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
    },
  } satisfies Preset.ThemeConfig,
};

export default config;

import type { SidebarsConfig } from '@docusaurus/plugin-content-docs';
import generatedApiSidebar from './docs/api/sidebar';

const sidebars: SidebarsConfig = {
  tutorialSidebar: [
    { type: 'doc', id: 'intro', label: 'Início' },
    {
      type: 'category',
      label: 'Primeiros passos',
      collapsed: false,
      items: [
        'primeiros-passos/instalacao',
        'primeiros-passos/primeira-partida',
      ],
    },
    {
      type: 'category',
      label: 'Como usar',
      collapsed: false,
      items: [
        {
          type: 'category',
          label: 'Partida',
          items: [
            'como-usar/lobby',
            'como-usar/multiplayer',
            'como-usar/configuracoes',
            'como-usar/como-jogar',
            'como-usar/bot-pela-api',
          ],
        },
        {
          type: 'category',
          label: 'Investir',
          items: [
            'como-usar/carteira',
            'como-usar/renda-variavel',
            'como-usar/renda-fixa',
            'como-usar/tesouro',
            'como-usar/gestoras',
            'como-usar/credito',
            'como-usar/extrato',
          ],
        },
        {
          type: 'category',
          label: 'Governo',
          items: [
            'como-usar/governo',
            'como-usar/eleicao-e-mapa',
            'como-usar/economia',
          ],
        },
        {
          type: 'category',
          label: 'Carreira',
          items: [
            'como-usar/profissao',
            'como-usar/meta',
            'como-usar/conquistas',
            'como-usar/estatisticas',
          ],
        },
        {
          type: 'category',
          label: 'Ferramentas',
          items: [
            'como-usar/estrategias',
            'como-usar/backtest',
            'como-usar/correlacao',
            'como-usar/central-de-dados',
            'como-usar/jornal',
          ],
        },
      ],
    },
    {
      type: 'category',
      label: 'Referência',
      collapsed: true,
      items: [
        'referencia/regras-da-partida',
        'referencia/tipos-de-partida',
        'referencia/tipos-de-ordem',
        'referencia/impostos',
        'referencia/metricas',
        'referencia/indicadores-tecnicos',
        'referencia/catalogo-de-estrategias',
        'referencia/catalogo-de-conquistas',
        'referencia/atalhos-de-teclado',
      ],
    },
    {
      type: 'category',
      label: 'Como funciona',
      collapsed: true,
      items: [
        'como-funciona/nota-da-partida',
        'como-funciona/futuro-gerado',
        'como-funciona/governo-eleicao',
        'como-funciona/governo-medidas-e-economia',
        'como-funciona/governo-congresso-e-impeachment',
        'como-funciona/gestoras',
        'como-funciona/renda-fixa-e-tesouro',
        'como-funciona/correlacao',
        'como-funciona/profissoes',
        'como-funciona/preco-e-ofertas',
      ],
    },
    {
      type: 'category',
      label: 'Desenvolvimento',
      collapsed: true,
      items: [
        'desenvolvimento/intro-dev',
        'desenvolvimento/setup',
        'desenvolvimento/estrutura-pastas',
        'desenvolvimento/convencoes-frontend',
        'desenvolvimento/estrategias',
        'desenvolvimento/ciclo-banco-dados',
        'desenvolvimento/modelo-banco-dados',
        'desenvolvimento/diagrama-banco-dados',
        'desenvolvimento/logs',
        'desenvolvimento/contribuindo',
        'desenvolvimento/versionamento',
        {
          type: 'category',
          label: 'Notas internas',
          collapsed: true,
          items: [
            'desenvolvimento/notas-internas/async-vs-sync',
            'desenvolvimento/notas-internas/investigando-lentidao',
            'desenvolvimento/notas-internas/cotacoes-em-lote',
            'desenvolvimento/notas-internas/ordenacao-tabelas',
            'desenvolvimento/notas-internas/pausa-e-negociacao',
            'desenvolvimento/notas-internas/calibrando-profissoes',
            'desenvolvimento/notas-internas/dados-derivados',
          ],
        },
      ],
    },
  ],

  apisidebar: generatedApiSidebar,
};

export default sidebars;

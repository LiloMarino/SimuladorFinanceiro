# Versionamento

O projeto segue o [SemVer](https://semver.org/lang/pt-BR/): `MAIOR.MENOR.CORREÇÃO`, como em `2.1.3`. O número responde a uma pergunta sobre quem já tem o app instalado: **atualizar vai quebrar alguma coisa?**

O número diz compatibilidade, não maturidade: nada na release diz que o jogo está em fase de testes.

## Quando sobe cada número

| Sobe | Quando | Exemplo |
| --- | --- | --- |
| **Correção** (2.0.1) | corrige bug, sem feature nova | uma tela que errava um número |
| **Menor** (2.1.0) | feature nova e nada quebra: as partidas salvas abrem e o `config.toml` antigo funciona | bots, modo Especialista, indicadores técnicos |
| **Maior** (3.0.0) | algo deixa de funcionar para quem atualiza: partida salva que não abre, chave do `config.toml` removida ou renomeada, troca de banco sem migrar os dados | trocar o Postgres pelo SQLite sem importar os dados |

Migration que acrescenta tabela ou coluna não é maior, porque a aplicação das migrations a faz sozinha nas partidas salvas. Cortar o caminho de atualização de uma versão antiga, quando as migrations dela deixam de existir, é maior: veja [Uma migration por versão](./ciclo-banco-dados.md#uma-migration-por-versão). Ritmo: um marco concluído vira uma versão menor, correção solta vira correção, e a maior só com quebra de compatibilidade. Uma expansão grande se destaca pelo nome da versão, e não pela maior: sem quebra, ela sai como menor.

## A versão maior junta as quebras

A maior nasce de uma quebra que o trabalho exige. Quando ela acontece, o marco dela aproveita a quebra inteira, porque para quem atualiza o custo é o mesmo, pago uma vez:

- **A retrocompatibilidade sai toda.** Leitura tolerante de formato antigo, valor padrão que só existe para a partida salva da versão anterior, chave antiga do `config.toml` aceita por apelido, conversão de evento ou de JSON guardado: tudo o que só serve a quem vem de antes é removido no mesmo marco.
- **O que esperava uma quebra entra junto.** Otimizações e remodelagens que ficaram na solução compatível para não quebrar, inclusive o banco redesenhado sem migration a partir da versão anterior: a linha de migrations recomeça numa só, e o banco antigo vai para o backup ([Uma migration por versão](./ciclo-banco-dados.md#uma-migration-por-versão)).

Entre duas maiores tudo segue compatível. Mudança que só fica limpa quebrando vira item anotado para o marco da próxima maior, em vez de ganhar mais uma camada de compatibilidade. O changelog da maior diz o que deixou de valer.

## O número sai dos commits

Os commits seguem o [Conventional Commits](https://www.conventionalcommits.org/pt-br/): `tipo: Descrição`, sem escopo. O [git-cliff](https://git-cliff.org/) lê os commits desde a última tag e calcula a próxima versão:

| Commit | Pede |
| --- | --- |
| `fix:`, `docs:`, `refactor:`, `build:`, `test:`, `chore:`, `ci:`, `perf:`, `style:` | correção |
| `feat:` | menor |
| `feat!:`, `fix!:` (um `!` depois do tipo) | maior |
| sem tipo | nada: não move o número |

O `!` é a única marca de quebra de compatibilidade, e quem faz o commit que quebra é quem o coloca. Vale para qualquer tipo, até `fix!:`.

## Changelog

O `CHANGELOG.md` da raiz é gerado pelo mesmo `git-cliff`, sem edição manual: `feat:` vira "Novidades", `fix:` vira "Correções", e os outros tipos ficam de fora. Cada seção diz se as partidas salvas e o `config.toml` continuam valendo. A seção da versão vira a descrição da release no GitHub e a página [Novidades](../novidades.md) destes docs. O app também a mostra, no lobby: cada frase do resumo vira um item de lista.

### Nome e resumo da versão

Uma versão pode ter um nome e um parágrafo de resumo. Escreva um arquivo de texto: a primeira linha é o nome, e o resto é o resumo, que abre a seção da versão.

```text
Governo & Política

A expansão traz partidos, eleição, mandato, medidas e aprovação do governo.
Suas partidas salvas da 2.3 abrem direto.
```

Passe o arquivo ao `pnpm release --message-file CAMINHO`. O título da seção vira `## 3.0.0 Governo & Política (25/10/2026)`, e o título da release no GitHub, `v3.0.0 Governo & Política`. Sem o arquivo, a versão não tem nome e o título é só `v3.0.0`.

## Publicando uma versão

1. `pnpm release` (ou `pnpm release --message-file CAMINHO`, para dar nome e resumo à versão) calcula a versão pelos commits, grava no `pyproject.toml` (a fonte única do número) e no `uv.lock`, regenera o `docs/openapi.json` e acrescenta a seção ao `CHANGELOG.md`. Se o `pyproject.toml` já estiver acima do calculado, o número fica como está.
2. Se a versão que sai é menor ou maior, congele a documentação dela (veja [abaixo](#a-documentação-de-cada-versão)). Sem isso, o `pnpm release` avisa e segue.
3. Revise o diff e commite como `chore: Versão X.Y.Z`.
4. Dispare o workflow **Release Multi-Plataforma** no GitHub. Ele lê a versão do `pyproject.toml`, confere que não está abaixo da pedida pelos commits, gera os executáveis e cria a tag e a release.

## A documentação de cada versão

A documentação guarda uma cópia para cada versão menor do jogo (5.1, 5.2); uma correção (5.1.1) usa a da menor dela. A última cópia é a que o site abre, a pasta `docs/docs/` aparece como **Próxima** e um seletor na barra do topo troca de versão.

Um link entre páginas da documentação é o caminho relativo do arquivo, com a extensão (`../como-usar/lobby.md`), e assim cada cópia aponta para as páginas da própria versão.

A [referência da API](/api) fica fora das cópias: ela mostra sempre a versão em desenvolvimento.

Congele quando a documentação da versão estiver escrita, depois do `pnpm release`, para as Novidades da cópia já incluírem a versão. Parte das páginas é gerada e não fica no git, então gere antes de congelar:

```bash
pnpm --dir docs generate:erd
pnpm --dir docs generate:changelog
pnpm --dir docs docusaurus docs:version X.Y
```

Commite o `versions.json`, a pasta `versioned_docs/` e a pasta `versioned_sidebars/`.

Se o jogo sair numa versão mais nova que a última congelada, todas as páginas mostram um aviso de que a documentação está atrás, com um link para as Novidades. O aviso some quando a versão é congelada.

O link que o jogo abre leva a versão dele (`/5.1/como-usar/lobby`) quando ela está congelada na hora em que o executável é gerado. Esse endereço continua valendo depois que sair uma versão mais nova.

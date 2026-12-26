# Contribuindo

Reportes de bug e sugestões são sempre bem-vindos 🙂

- 🐛 **Achou um bug?** Abra uma [Issue](https://github.com/LiloMarino/SimuladorFinanceiro/issues/new/choose).
- 💡 **Tem uma ideia, sugestão ou dúvida?** Conte nas [Discussions](https://github.com/LiloMarino/SimuladorFinanceiro/discussions).

## O que ajuda num reporte de bug

- **A versão**, que está na primeira linha do `app.log`.
- **O que você fez**, passo a passo, até o bug aparecer.
- **O que você viu** e o que esperava ver. Uma foto da tela ajuda.
- **O log**: o `app.log` e, se houve erro, o `error.log`. No jogo, **Abrir pasta de logs**, em [Configurações](../como-usar/configuracoes.md), leva até eles; a página [Logs](./logs.md) explica cada um. Dê uma lida antes de colar: a Issue é pública, e o log traz endereços da sua rede e nomes de jogadores.

## Convenções do código

### Checagem

Na raiz, rode a checagem completa (ruff, deptry, pyright, pytest, oxlint, oxfmt, tsc, knip e vitest). Se ela acusar formatação, `pnpm format` formata o backend e o frontend:

```bash
pnpm run check
```

Dois casos pedem um passo a mais:

* Mudou uma rota ou DTO do backend: rode `pnpm openapi`, que regenera o `docs/openapi.json` e os tipos do frontend (o teste de OpenAPI falha se estiverem defasados)
* Mudou os models: rode `pnpm db:revision "descrição"` para gerar a migration, como explica o [Ciclo de Desenvolvimento com BD](./ciclo-banco-dados.md)

Os testes que usam banco precisam do `POSTGRES_DATABASE_URL` configurado; sem ele, são pulados.

Os testes que jogam partidas inteiras levam a marca `slow` e rodam à parte, com `pnpm run test:slow`. A checagem das Actions, que roda antes de cada release, inclui os dois.

### Commits

A mensagem do commit é só a linha de assunto, no formato `tipo: Descrição`: o tipo em minúsculas (`feat`, `fix`, `docs`, `refactor`, `build`, `test`, `chore`, `ci`, `perf` ou `style`), sem escopo, e a descrição em português, no particípio e com a primeira letra maiúscula (`fix: Corrigido o saldo negativo na compra`).

O commit que quebra compatibilidade (partida salva que deixa de abrir, chave do `config.toml` removida ou renomeada) leva um `!` depois do tipo: `feat!: Removido o campo X do config.toml`. É dos commits que sai o número da próxima versão, como explica a página [Versionamento](./versionamento.md).

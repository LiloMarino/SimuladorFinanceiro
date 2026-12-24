# Contribuindo

O simulador é um projeto de **uma pessoa só**, com um plano definido: o [roadmap](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/ROADMAP.md) diz o que entra em cada versão. Por isso a contribuição começa por uma conversa, e o código vem depois do combinado.

| Você quer | Onde começa | O que acontece |
|---|---|---|
| Avisar de um defeito | [Issue](https://github.com/LiloMarino/SimuladorFinanceiro/issues/new/choose) | O defeito é confirmado e, se você quiser corrigir, combinamos ali mesmo |
| Propor uma ideia ou tirar uma dúvida | [Discussion](https://github.com/LiloMarino/SimuladorFinanceiro/discussions) | A ideia entra se combinar com o roadmap |
| Enviar código | Uma Issue já aceita | O pull request cita o número dela |

**Pull request sem uma Issue aceita pode ser fechado sem revisão.** Conversar antes evita que você gaste tempo em algo que o projeto não vai usar. Correção de defeito é bem-vinda; funcionalidade nova depende do plano.

## Avisar de um defeito

O modelo de Issue pede quatro coisas:

- **A versão**, que está na primeira linha do `app.log`.
- **O que você fez**, passo a passo, até o defeito aparecer.
- **O que você viu** e o que esperava ver.
- **O log**: o `app.log` e, se houve erro, o `error.log`. No jogo, **Abrir pasta de logs**, em [Configurações](../como-usar/configuracoes.md), leva até eles; a página [Logs](./logs.md) explica cada um. Leia antes de colar: a Issue é pública, e o log traz endereços da sua rede e nomes de jogadores.

---

## Enviar código (pull request)

Com a Issue aceita, o caminho é este.

### 1. Fork e clone

```bash
git clone https://github.com/<seu-usuario>/SimuladorFinanceiro.git
cd SimuladorFinanceiro
```

(opcional, mas recomendado)

```bash
git remote add upstream https://github.com/LiloMarino/SimuladorFinanceiro.git
```

---

### 2. Crie uma branch

```bash
git checkout -b feature/minha-alteracao
```

Sugestões de prefixo:

* `feature/` – funcionalidade nova
* `fix/` – correção de bug
* `docs/` – documentação
* `refactor/` – refatoração

---

### 3. Faça as mudanças

* Mantenha a alteração **focada**
* Fique no que a Issue combinou; o que aparecer no caminho vira outra Issue

---

### 4. Confira, commite e envie

Na raiz, rode a checagem completa (ruff, deptry, pyright, pytest, oxlint, oxfmt, tsc, knip e vitest). Se ela acusar formatação, `pnpm format` formata o backend e o frontend:

```bash
pnpm run check
```

Dois casos pedem um passo a mais:

* Mudou uma rota ou DTO do backend: rode `pnpm openapi`, que regenera o `docs/openapi.json` e os tipos do frontend (o teste de OpenAPI falha se estiverem defasados)
* Mudou os models: rode `pnpm db:revision "descrição"` para gerar a migration, como explica o [Ciclo de Desenvolvimento com BD](./ciclo-banco-dados.md)

Os testes que usam banco precisam do `POSTGRES_DATABASE_URL` configurado; sem ele, são pulados.

Os testes que jogam partidas inteiras levam a marca `slow` e rodam à parte, com `pnpm run test:slow`. A checagem das Actions, que roda antes de cada release, inclui os dois.

```bash
git add .
git commit -m "feat: Adicionada a descrição curta da mudança"
git push origin feature/minha-alteracao
```

A mensagem do commit é só a linha de assunto, no formato `tipo: Descrição`: o tipo em minúsculas (`feat`, `fix`, `docs`, `refactor`, `build`, `test`, `chore`, `ci`, `perf` ou `style`), sem escopo, e a descrição em português, no particípio e com a primeira letra maiúscula (`fix: Corrigido o saldo negativo na compra`).

O commit que quebra compatibilidade (partida salva que deixa de abrir, chave do `config.toml` removida ou renomeada) leva um `!` depois do tipo: `feat!: Removido o campo X do config.toml`. É dos commits que sai o número da próxima versão, como explica a página [Versionamento](./versionamento.md).

---

### 5. Abra o pull request

* Base: `main`
* Cite a Issue aceita (`Closes #123`)
* Descreva **o que mudou** e **por quê**

---

## Prazo

Uma pessoa só revisa tudo, então a resposta pode demorar.

---

## Licença

Ao contribuir, você concorda que seu código será licenciado sob **GPL-3.0**, assim como o restante do projeto.


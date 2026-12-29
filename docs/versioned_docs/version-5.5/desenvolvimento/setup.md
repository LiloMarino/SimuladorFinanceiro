# Setup do Ambiente

Configure seu ambiente de desenvolvimento para contribuir com o projeto.

## Pré-requisitos

Antes de começar, instale as seguintes ferramentas:

- **Git** — [Baixar](https://git-scm.com/)
- **uv** — [Instalar](https://docs.astral.sh/uv/getting-started/installation/) (instala o Python 3.13 e as dependências automaticamente)
- **Node.js** — [Baixar](https://nodejs.org/) (versão 20 ou mais nova)
- **pnpm** — Instale com `npm install -g pnpm`
- **PostgreSQL** — [Baixar](https://www.postgresql.org/)

---

## 1. Clone o Repositório

```bash
git clone https://github.com/LiloMarino/SimuladorFinanceiro.git
cd SimuladorFinanceiro
```

---

:::tip[Atalho]
Na raiz, `pnpm run setup` faz os passos 2 e 3 de uma vez: `uv sync --dev` no backend e `pnpm install` no frontend. Falta só configurar o `.env`.
:::

## 2. Setup do Backend (Python)

### Instalar Dependências

O projeto usa **uv** para gerenciar Python e dependências. Não é necessário criar um virtualenv manualmente — o uv faz isso automaticamente.

```bash
uv sync
```

Isso criará o virtualenv em `.venv`, instalará todas as dependências do projeto e gerará (ou validará) o lockfile `uv.lock`.

Para instalar dependências de desenvolvimento também (pytest, ruff, pyright, etc.):

```bash
uv sync --dev
```

### Configurar Variáveis de Ambiente

O projeto requer PostgreSQL. Configure a connection string via arquivo `.env`.

```bash
# Copiar arquivo de exemplo
cp example.env .env

# Editar .env com suas credenciais do PostgreSQL
nano .env  # ou use seu editor preferido
```

**Exemplo de configuração:**
```env
POSTGRES_DATABASE_URL=postgresql+psycopg://postgres:senha@localhost:5432/simulador_financeiro
```

---

## 3. Setup do Frontend (React + TypeScript)

### Instalar Dependências

```bash
cd frontend
pnpm install
```

Isso instalará todas as dependências do frontend, incluindo:
- React 19
- TypeScript
- Vite
- TailwindCSS
- Recharts
- E outras

---

## 4. Executar Localmente

### Opção 1 — Iniciar tudo de uma vez (recomendado)

Na raiz do projeto:

```bash
pnpm dev
```

Isso instala o que os arquivos de lock pedem (`pnpm run deps`), para as dependências locais acompanharem cada `git pull`, e usa `concurrently` para iniciar o backend e o frontend simultaneamente em um único terminal.

:::tip[Swagger Docs]
Acesse `http://localhost:8000/docs` para ver a documentação interativa da API (Swagger UI).
:::

### Opção 2 — Iniciar separadamente

**Terminal 1 — Backend:**

```bash
uv run python main.py
```

O backend rodará em: **`http://localhost:8000`**

**Terminal 2 — Frontend:**

```bash
cd frontend
pnpm dev
```

O frontend rodará em: **`http://localhost:5173`**

Abra este endereço no navegador para acessar a aplicação.

---

## 5. Verificar que Tudo Está Funcionando

Para checar o código por inteiro (lint, tipos e testes do backend e do frontend), rode `pnpm run check` na raiz.

Se ambos os servidores estiverem rodando sem erros:

- ✅ **Backend:** Acesse `http://localhost:8000/docs` (deve mostrar o Swagger)
- ✅ **Frontend:** Acesse `http://localhost:5173` (deve mostrar a interface)
- ✅ **Conexão:** O frontend deve conseguir se comunicar com o backend

---

## Configuração Adicional

### Banco de Dados

O projeto usa PostgreSQL. Configure o `.env` com a connection string do PostgreSQL:

1. Instale o PostgreSQL
2. Configure o `.env` com a connection string do PostgreSQL
3. Reinicie o backend - as tabelas e o banco serão criados automaticamente

### Configuração TOML

Na primeira execução, um arquivo `config.toml` será criado automaticamente com configurações padrão. Você pode editá-lo para personalizar:

```toml
[simulation]
start_date = "2000-01-01"
end_date = "2026-01-01"
starting_cash = 10000.00
monthly_contribution = 0.0
price_impact_enabled = false  # Padrão do lobby para o impacto de preço das ordens
price_impact_k = 0.02         # Intensidade do impacto
price_impact_decay_days = 20  # Pregões até o preço voltar ao histórico

[host]
nickname = "host"

[server]
port = 8000
# preferred_vpn = "radmin"  # opcional: "radmin", "hamachi" ou "tailscale"

[logging]
logs_path = "logs"

[debug]
enabled = false  # true liga o modo debug (veja abaixo)
sql = false      # com o debug ligado, grava o SQL no database.log
```

Os valores de `[simulation]` são o padrão de fábrica das regras da partida. Depois que o host edita as regras no lobby, o banco guarda as últimas usadas e elas passam a valer no lugar do arquivo; para o `config.toml` voltar a mandar, use **Restaurar padrões** na janela **Regras da partida**.

Rodando do código-fonte, o programa do link pela internet (`cloudflared`) é baixado no primeiro uso para a pasta `cloudflared/` na raiz, fora do git; no executável, para a pasta do app. Os dois links do convite, o da rede local e o da internet, apontam para a porta do backend, que entrega o front buildado em `backend/static`. O `pnpm dev` refaz esse build ao subir; o que você mudar no front depois disso chega a quem abre o link com `pnpm --dir frontend exec vite build`.

O proxy do `pnpm dev` do frontend (`/api` e `/socket.io`) segue o `[server] port` deste arquivo, ou 8000 quando ele não existe. Ao mudar a porta, reinicie o `pnpm dev`.

O que cada arquivo de `logs_path` guarda e o que aparece no terminal está em [Logs](./logs.md).

### Modo debug

O modo debug serve para investigar lentidão e comportamento estranho na máquina de quem joga. Ele é decidido **ao subir o servidor**: não existe botão na interface, e para mudá-lo é preciso fechar e abrir o app de novo. Vem desligado, tanto em desenvolvimento quanto no executável. Para ligar, use uma das formas:

- `enabled = true` na seção `[debug]` do `config.toml`;
- `--debug` na linha de comando, que liga mesmo com o `config.toml` desligado:

  ```bash
  uv run python main.py --debug
  # ou, no executável
  SimuladorFinanceiro.exe --debug
  ```

Ligado, o modo debug:

- grava o `DEBUG` do código do app (ordem recebida e casada, dia simulado, importação por ticker, cada requisição HTTP) no `app.log` e nos arquivos por área (`simulation.log`, `realtime.log`, `import.log`). As bibliotecas (`sqlalchemy`, `engineio`, `socketio`, `urllib3`, `asyncio`) continuam em `WARNING`, o `error.log` segue só com `ERROR` e `CRITICAL`, e o terminal não muda;
- com `sql = true`, grava as consultas SQL no `database.log` (e só nele);
- mostra as ferramentas do TanStack Query (o botão no canto da tela) e libera os logs `debug` e `log` do console do navegador, inclusive no executável. Desligado, o front se comporta igual em desenvolvimento e no executável;
- libera o painel **Desempenho** (só para o host), que mede onde o tempo vai na partida. Veja [Investigando lentidão](./notas-internas/investigando-lentidao.md).

O servidor informa o modo em `GET /api/settings` (campo `debug`, somente leitura).

### Console do modo debug

Com o modo debug ligado, o host ganha um console de comandos para montar situações de teste sem esperar o jogo chegar nelas. Abra e feche com `´` (ou `` ` `` ou `~`, a tecla à esquerda do `1` e a do acento agudo, conforme o teclado). Enquanto você digita, uma lista acima do campo mostra as sugestões para a palavra em curso (comandos e, depois, os argumentos: jogadores da sala, ativos, títulos em oferta, imprevistos, siglas de partido), e a sugestão em destaque aparece em cinza dentro do campo. As setas para cima e para baixo escolhem a linha, `Tab` (ou a seta para a direita, com o cursor no fim) aceita, e logo acima do campo uma linha em cinza mostra a assinatura do comando, com o argumento da vez em destaque. Sem a lista, as setas voltam nos comandos já enviados. `Esc` fecha a lista e, apertado de novo, o console.

Os comandos valem para a partida em andamento (sem partida, o console recusa), levam o jogador pelo apelido e rodam sob o lock da partida:

| Comando | O que faz |
| --- | --- |
| `help [comando]` | Lista os comandos, ou explica um. |
| `add_cash <jogador> <valor>` | Soma ao caixa (negativo retira); o caixa não fica negativo. |
| `set_cash <jogador> <valor>` | Leva o caixa ao valor, gravando a diferença como depósito ou saque. |
| `give_stock <jogador> <ticker> <quantidade>` | Põe ativos na carteira ao preço do dia, sem debitar o caixa. Quem está vendido a descoberto no ativo recompra antes. |
| `give_title <jogador> <título> <valor>` | Aplica em um título de renda fixa em oferta, sem debitar o caixa. |
| `give_event <jogador> <evento>` | Aplica um imprevisto como se tivesse sido sorteado. A demissão grava o dia e vale como a sorteada: paga o FGTS, corta o salário do mês seguinte e aparece no resumo e no histórico da vida. |
| `give_presidency <jogador>` | O jogador assume hoje a presidência pelo partido dele, até a próxima posse do calendário. |
| `start_impeachment` | Abre o pedido de impeachment do presidente em exercício. |
| `set_selic <taxa>` | Decide a Selic de amanhã até a próxima reunião do Copom (só com a Selic do governo). |
| `set_grade <ticker> <nota>` | Dá hoje a nota (de `AAA` a `CCC`) à empresa da ação, e a ação e as debêntures passam a valer por ela; a virada do mês calcula a nota de novo. O calote por sorteio continua pedindo dois meses seguidos em `CCC`. |
| `force_default <ticker>` | No pregão seguinte, a empresa da ação dá calote em todas as debêntures em aberto, com qualquer nota. Sem debênture em aberto, o comando recusa. A marca vale enquanto a partida está aberta: fechada antes do pregão, o calote precisa ser pedido de novo. |
| `join_party <jogador> <sigla>` | Filia o jogador a um partido, já valendo para a próxima eleição. |
| `pass_exam <jogador>` | Garante a aprovação do Administrador inscrito no concurso. |
| `unlock_achievement <jogador> <código>` | Desbloqueia a conquista e dispara o aviso na tela do jogador, como se ele a tivesse ganhado. |
| `reset_achievements [código] [confirmar]` | Apaga as conquistas e o progresso de quem digitou, todas ou só a do código, para elas saírem de novo na mesma partida. Sem `confirmar`, só diz o que vai apagar. O placar do desafio da vela fica, e as conquistas dele voltam no pregão seguinte. |
| `unban_fund <jogador>` | Encerra a quarentena de 6 meses para fundar uma gestora ou um banco. |

Dá para chamar sem a interface, com o cookie `client_id` do host (porta 8000, ou a de `[server] port`):

```bash
# catálogo com as escolhas atuais de cada argumento
curl -b "client_id=<id do host>" http://localhost:8000/api/debug/commands

# uma linha de comando; a recusa volta como erro em português
curl -b "client_id=<id do host>" -H "Content-Type: application/json"   -d '{"line": "add_cash murilo 10000"}' http://localhost:8000/api/debug/command
```

As duas rotas respondem 404 com o modo debug desligado e 403 para quem não é o host.

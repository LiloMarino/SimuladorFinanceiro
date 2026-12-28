# Modelo do banco

O schema nasce dos models em `backend/core/models/models.py` e vive numa migration inicial só (`backend/migrations/versions`). Este guia mostra as regras que o próprio banco garante, para quem for mexer nele. O desenho completo das tabelas está no [Diagrama do Banco de Dados](./diagrama-banco-dados.mdx).

## Um jogador, uma tabela

Pessoa, bot, gestora e Fundo Soberano são linhas de `players`, distinguidas por `kind` (`HUMAN`, `BOT`, `FUND`, `SOVEREIGN_FUND`). É por `players.id` que eventos, snapshots e carteira se penduram: um jogador novo não pede tabela nova de eventos.

As colunas que só um tipo preenche são forçadas por CHECK, e nenhuma linha fica meio preenchida:

| Coluna | Preenchida em | CHECK |
| --- | --- | --- |
| `user_id` | `HUMAN` | `players_user_by_kind_check` |
| `nickname` | `BOT` (o apelido da pessoa mora em `users`) | `players_nickname_by_kind_check` |
| `color`, `team`, `party` | `HUMAN` e `BOT` | `players_color_by_kind_check`, `players_team_party_by_kind_check` |

O bot não é um usuário: não tem conta, só a linha em `players` com o apelido próprio. O Fundo Soberano é único por partida (índice único parcial `players_sovereign_fund_key`, `WHERE kind = 'SOVEREIGN_FUND'`).

A entidade de jogador, como a gestora, é um subtipo em dois níveis. `ventures` guarda o que toda entidade tem: o ticker, o fundador, o gestor, as cotas, o formador de mercado e o dia da quebra. `ventures.id` é o `players.id`, a chave composta `(id, kind)` aponta para `players(id, kind)` e o `ventures_kind_check` limita o `kind` aos tipos que são entidade. `funds.id` é o `ventures.id` e guarda o que só a gestora tem (taxas, desempenho, rendimentos, tipo de risco, fusão), com o CHECK da própria `funds` fixando `kind = 'FUND'`: só um jogador do tipo `FUND` pode ter linha em `funds`. Um tipo novo de entidade entra no `ventures_kind_check` e ganha a própria tabela de subtipo.

O histórico comum (dias, ofertas, emissões, direitos, recompras, assembleias e votos) mora nas tabelas `venture_*`. O que só as pautas de um tipo levam a votação fica numa tabela do tipo: `fund_assembly_terms` tem uma linha por assembleia de taxa, de tipo de risco ou de fusão, presa a ela pela chave `(simulation_id, assembly_id, agenda)`, com um CHECK por campo amarrando-o à pauta.

## A partida do evento é a do jogador

Quem tem `simulation_id` e `player_id` (eventos, snapshots, profissão) referencia `players(simulation_id, id)` numa chave composta. O banco recusa um evento da partida A atribuído a um jogador da partida B, sem validação no código. O alvo dessa chave é a UNIQUE `players_simulation_id_id_key`.

## Uma tabela por família de evento, com CHECK por tipo

`event_cashflow` e `event_credit` guardam todos os tipos da família numa tabela só. A coluna que só existe em certos tipos é nula nos demais, e o CHECK amarra uma coisa à outra. Exemplo, em `event_credit`:

```sql
CHECK ((installment_number IS NOT NULL) =
       (event_type IN ('INSTALLMENT_LATE', 'INSTALLMENT_PAID',
                       'OVERDUE_PAID', 'PAYROLL_INSTALLMENT')))
```

Os conjuntos de tipos moram como constante em `backend/core/enum/__init__.py` (`CREDIT_TYPES_WITH_INSTALLMENT`, `CASHFLOW_TYPES_WITH_QUANTITY`, `PLAYER_KINDS_WITH_USER`…) e o CHECK é gerado deles (`_in` em `models.py`). Tipo novo de evento que carrega a coluna entra no conjunto, e o CHECK novo vai na migration.

## ENUM nativo, gerado do enum do Python

Cada enum do domínio é um tipo `ENUM` do Postgres (`player_kind`, `cashflow_event_type`, `credit_event_type`, `government_event_type`, `news_type`…), criado por `_native_enum` com os valores do enum do Python. O que isso pede de migration:

| Mudança | Migration |
| --- | --- |
| Valor novo | `ALTER TYPE <nome> ADD VALUE '<valor>'`, à mão ([ciclo com o banco](./ciclo-banco-dados.md#o-que-o-autogenerate-não-cobre)) |
| Valor novo num conjunto de CHECK | `drop_constraint` e `create_constraint` à mão, com o texto novo do CHECK; o `test_constraints_and_indexes_match_models` acusa o CHECK que a migration deixou velho |
| Tipo novo | `sa.Enum(...).create(...)` antes da coluna que o usa; o `downgrade` o dropa com `sa.Enum(name=...).drop(op.get_bind())` |

## Eventos do governo

`event_government` é uma linha por acontecimento político: `event_type` (enum nativo), `payload` (JSONB) e `event_date`, lida em ordem de `id`. O formato de cada payload é declarado em `backend/features/government/event_payloads.py`, um `TypedDict` por tipo, e `state.py` o entrega tipado ao handler do evento: `replay(events)` refaz o estado político aplicando os eventos em sequência. O JSONB em si não tem esquema no banco; quem o confere é o type checker, nos handlers.

## Cópias derivadas, gravadas pelo motor

O motor grava, junto da fonte, o que seria caro de recalcular (princípio em [Dados derivados](./notas-internas/dados-derivados.md)):

- **`player_daily_stats`** tem a mesma chave do snapshot, `(simulation_id, player_id, day)`, e a chave composta para `snapshots` com `ON DELETE CASCADE`. O repositório do snapshot grava as duas linhas na mesma transação (`upsert_many` e `create_many`), e `backend/features/statistics/score.py::rebuild` as refaz a partir dos snapshots, pelo mesmo passo do motor.
- **Totais do snapshot** são colunas geradas pelo Postgres, somas inteiras das parcelas:

  ```python
  total_equity: Mapped[decimal.Decimal] = mapped_column(
      Numeric(20, 6), Computed(_SNAPSHOT_EQUITY_TOTAL, persisted=True), nullable=False
  )
  ```

  Nenhum código grava `total_equity` nem `total_networth`: a soma se recalcula a cada escrita das parcelas.
- **`event_equity.impact_factor`** guarda o fator de impacto do dia na linha do evento. O preço histórico de uma operação é `trade.price / trade.impact_factor` (`statistics/operations.py`).

## O pregão grava numa transação só

`Simulation.next_tick` roda o dia dentro de `unit_of_work` (`backend/core/decorators/transactional_method.py`). Ali, todo método `@transactional` grava na mesma sessão, e o commit sai no fim do dia, com os eventos dele. Os avisos de `notify` saem depois do commit, e a tela que relê ao recebê-los já encontra o dia gravado. Uma exceção no meio do dia desfaz tudo o que ele gravou, e a retomada parte do último dia inteiro (`test_tick_transaction`).

O passo que tolera falha sem parar a partida (noticiário, conquistas, retrospectiva, publicação das telas e prévias de ordem) roda num `savepoint()`: o erro desfaz só o que ele gravou, com os avisos dele e o que ele registrou em `on_rollback` para a memória, e o dia segue. Nas conquistas, cada jogador tem o próprio `savepoint()`. Fora desses passos, o erro de banco derruba o dia inteiro.

## Série comum e cópia da partida

`stock_price_history`, `stock_corporate_events` e `economic_indicator_history` têm `simulation_id` anulável: vazio é a série comum, preenchido é a cópia congelada daquela partida. A unicidade usa `NULLS NOT DISTINCT`, para que a série comum (`simulation_id` nulo) tenha uma linha por dia:

```python
UniqueConstraint(
    "stock_id", "price_date", "simulation_id",
    name="stock_price_history_key",
    postgresql_nulls_not_distinct=True,
)
```

Um índice parcial em `simulation_id IS NOT NULL` mantém a cascata do apagar da partida direto nas cópias. A leitura (`backend/core/repository/series_version.py`, `seen_by`) dá à partida a cópia que ela tem e a série comum onde não há cópia.

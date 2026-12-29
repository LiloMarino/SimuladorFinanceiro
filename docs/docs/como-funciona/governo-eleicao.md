---
description: Como o jogo transforma bandeiras, verba e ações de campanha em votos, e como os votos viram presidente e cadeiras no Congresso.
---

# A eleição por dentro

Esta página explica as regras da eleição presidencial da expansão **Governo & Política**: de onde vêm os votos, como a verba e as ações de campanha mexem neles, como funcionam as promessas, as federações e os dois turnos, como a pesquisa erra e como o jogo conta o capital político. Para saber o que clicar em cada tela, veja [Eleição e Mapa](../como-usar/eleicao-e-mapa.md); para o que acontece depois da posse, veja [Medidas e economia](./governo-medidas-e-economia.md) e [Congresso e impeachment](./governo-congresso-e-impeachment.md).

## Os eleitores e as bandeiras

O eleitorado do jogo se divide em **seis grupos**, cada um com um peso no total de votos:

| Grupo | Peso no eleitorado |
| --- | --- |
| Trabalhadores com carteira | 35% |
| Aposentados | 20% |
| Quem depende de auxílio | 15% |
| Empreendedores | 12% |
| Servidores | 10% |
| Investidores | 8% |

Cada partido escolhe **três bandeiras** entre seis valores: Mercado livre, Justiça social, Estabilidade, Desenvolvimento, Proteção ao poupador e Serviço público. Mercado livre e Justiça social se excluem: não dá para levantar as duas. Cada grupo quer ou rejeita cada valor numa escala de −1 (rejeita) a +1 (quer): os investidores querem Mercado livre (+1) e rejeitam Justiça social (−1); quem depende de auxílio é o contrário.

### Afinidade, apoio, rejeição e saldo

Para cada grupo, o partido tem quatro números, todos de 0 a 100:

- **Afinidade**: o quanto as bandeiras do partido combinam com o que o grupo quer. Parte de 20 e soma 12 pontos por ponto de posição do grupo nas bandeiras do partido (nunca fica abaixo de zero). Ex.: os investidores querem Mercado livre (+1), Estabilidade (+0,5) e Proteção ao poupador (+0,5); um partido com essas três bandeiras tem 20 + 12 × 2 = **44** de afinidade com eles. Com Justiça social no lugar de Mercado livre, a conta cai para 20 + 12 × (−1 + 0,5 + 0,5) = 20, e a afinidade é 20.
- **Apoio**: a afinidade mais o que a campanha somou. É o que o grupo "dá" ao partido, de 0 a 100.
- **Rejeição**: o que o grupo guarda contra o partido por ataques, promessas descumpridas, governo ruim ou favorecimento. A rejeição **só cai por reparo** (um evento de campanha, uma promessa cumprida); o tempo não a apaga.
- **Saldo**: apoio menos rejeição. É o saldo que decide o voto.

A fatia do grupo que vai para cada partido é proporcional ao **saldo positivo** dele, e os **indecisos** entram na conta como um saldo fixo de 15. Ex.: dois partidos com saldos 30 e 25 somam 55, e com os 15 dos indecisos a divisão é por 70: o primeiro leva 30 ÷ 70 = 43%, o segundo 25 ÷ 70 = 36% e os indecisos ficam com 21%. O voto do país é a soma dos seis grupos, cada um com o peso da tabela.

O apoio que a campanha constrói não é eterno: **cai pela metade a cada 91 dias** (cerca de 3 meses). Por isso gastar cedo rende menos do que gastar perto da eleição, e uma campanha parada vê o apoio derreter.

## Como a verba vira votos

O **apoio de campanha** de um partido cresce pela **raiz quadrada** do que ele gasta: dobrar a verba **não** dobra os votos. A conta de cada mês é

> pontos = √(verba do mês) ÷ 64

e o resultado é quantos pontos de apoio o partido ganha em cada grupo. Exemplos:

- **R$ 8.000** num mês: √8.000 ≈ 89,4; ÷ 64 = **1,4 ponto**.
- **R$ 16.000** no mês (o dobro): √16.000 ≈ 126,5; ÷ 64 = **2,0 pontos**, e não 2,8.

Os pontos de cada mês de campanha se somam (menos o desgaste de 91 dias). Por isso muitos contribuintes pequenos rendem mais votos por real do que um só doador grande.

### A verba do partido

Cada partido tem **um caixa só**. Nele entram o **fundo público** e as contribuições dos filiados; dele saem as ações de campanha. Quem decide o que fazer com o caixa é o partido, e não cada filiado.

**Fundo público.** Todo mês de campanha, no 1º dia útil, o país reparte **R$ 8.000 × o número de concorrentes** (corrigidos pelo IPCA, a inflação oficial). Metade vai **igual** para cada concorrente e metade **proporcional às cadeiras** da casa em exercício; sem casa eleita ainda, tudo é igual. Uma federação conta como **um** concorrente: o líder recebe o fundo e o parceiro, nada. Ex.: com 5 partidos o fundo é R$ 40.000; sem casa, cada um recebe R$ 8.000. Com uma casa de 101 cadeiras em que o partido A tem 20, A recebe 4.000 + 20.000 × 20 ÷ 101 = **R$ 7.960** e quem não tem cadeira recebe R$ 4.000; com 40 cadeiras, A recebe **R$ 11.920**.

**Contribuição dos filiados.** A contribuição de cada filiado é debitada do caixa dele no **1º dia útil de cada mês** de campanha, no valor definido, e entra no caixa do partido. Se faltar caixa naquele mês, a contribuição é **pulada** (não vira dívida) e vira uma pendência, "Sua contribuição de R$ 2.000,00 não foi paga em março, por falta de caixa", que some quando a contribuição seguinte é paga ou quando o valor muda.

Cada filiado também decide **para onde vai** a contribuição dele: para a **Presidência** (a campanha do candidato) ou para o **Congresso** (a disputa das cadeiras), por um controle deslizante em passos de 5%. Os atalhos são 100/0, 60/40, 50/50 e 0/100. Quem se filia a um partido sem chapa manda tudo para o Congresso. Ao fundar, o fundador define a contribuição e a divisão, e a contribuição pode ser zero: ela sai do caixa dele todo dia 1º e não volta.

**A sobra vira propaganda.** O que o partido **não gasta em ações** no mês vira propaganda nos seis grupos de eleitores, **com metade da força** das ações:

> pontos = √(sobra) ÷ 128

e isso acontece no fechamento do mês e na véspera do 1º turno. Ex.: R$ 16.000 parados rendem √16.000 ÷ 128 ≈ **1,0 ponto**, enquanto R$ 15.900 gastos em ações rendem cerca de 2,2 pontos no total. Guardar o dinheiro rende pouco; gastá-lo cedo em ações rende mais. Das sobras, 30% vão para a disputa do Congresso.

## As ações de campanha

Qualquer filiado pode fazer uma ação de campanha, paga **da própria carteira**, em nome do partido. Há quatro:

| Ação | Preço de referência | Ganho normal | Atinge |
| --- | --- | --- | --- |
| Propaganda na TV | R$ 6.000 | 0,75 ponto | todos os grupos |
| Evento | R$ 2.500 | 1,5 ponto | um grupo à escolha; repara até 1 ponto de rejeição dele |
| Comício | R$ 800 | 0,5 ponto | um grupo à escolha |
| Ataque ao rival | R$ 2.500 | 1,5 ponto | um grupo à escolha; o ganho sai do rival |

Os preços são corrigidos pelo IPCA. O resultado de cada ação depende de um **dado de 20 faces (d20)**: a TV rola dois dados e vale o maior; as demais rolam um.

| Dado | Resultado | Multiplica o ganho por |
| --- | --- | --- |
| 1 | Desastre | −2 |
| 2 a 6 | Fraco | 0,5 |
| 7 a 14 | Normal | 1 |
| 15 a 19 | Bom | 1,5 |
| 20 | Viral | 3 |

Ex.: um evento (ganho normal de 1,5 ponto) que tira 17 rende 1,5 × 1,5 = 2,25 pontos no grupo escolhido; que tira 1 custa 3 pontos. O comício é a aposta de risco: os extremos dele valem o dobro. No ataque, o ganho é tirado do rival, e no desastre o ataque soma **rejeição a quem atacou**. O evento, além de somar apoio, repara rejeição (até 6 pontos por campanha, em cada grupo).

**Repetir cansa.** Fazer a mesma ação no mesmo grupo mais de uma vez no mês rende a metade da anterior: 100%, 50%, 25%.

O computador gasta 60% da verba dele em ações.

## As promessas

A **promessa** é uma medida concreta com alvo, que a chapa anuncia na campanha: "imposto geral até 12%", "gasto com auxílio até 2% do PIB", "isentar o setor de energia". A promessa mexe no voto dos grupos na hora do anúncio e é cobrada no fim do mandato. Não se promete "somar pontos ao IR de um setor", e uma promessa sobre estatal não mexe nos valores do eleitor.

- **Quantas.** Até **3 promessas** por chapa na campanha, e **4** no 2º turno. Quem promete só acrescenta: não retira nem troca depois.
- **O que rende.** Cada **passo de referência** da medida rende **4 pontos de apoio** multiplicados pela reação do grupo. Os passos são: 2 pontos de imposto no consumo, na folha e no IR de pessoas; 5 pontos no IR de empresas, na CSLL dos bancos, nas alíquotas de ações, de renda fixa e de setor; 10 no day trade; 15 nas LCI/LCA; R$ 20 mil de isenção de ações; 0,5 ponto do PIB em auxílio, obras e custeio; 3 pontos nos reajustes. Quem **quer** a medida rende multiplicado por (1 − rejeição ÷ 100): com 6 pontos e rejeição 9, rendem 5,5. Quem **não quer** tira o apoio cheio.
- **O balanço no fim do mandato.** A promessa **cumprida** soma afinidade (3 pontos por passo, vezes o quanto o grupo queria) e repara 8 pontos de rejeição por passo. A promessa **descumprida** soma rejeição: 8 pontos vezes o que faltou, e 1,5 vez mais se o governo foi na direção contrária.
- **Voltar atrás custa.** Retirar, trocar ou baixar o alvo de uma promessa depois do anúncio custa metade da rejeição de descumprir.
- **Já pesa antes de governar.** Com as chapas fechadas, metade do efeito do que já está em vigor no governo pesa no voto.

O computador promete duas medidas por regra de perfil.

## Federações

Dois partidos podem se unir numa **federação**: uma chapa só na eleição e uma lista só no Congresso. Serve para quem, sozinho, ficaria abaixo da **barreira** (a fatia mínima de votos que um partido precisa para ter cadeira, 5% dos votos válidos). Ex.: dois partidos com 3% e 4% passam juntos de uma barreira de 5%; sozinhos, nenhum dos dois elege deputado.

**Propor e responder.** O fundador propõe a qualquer momento, inclusive no lobby, escolhendo o partido (de jogadores ou do computador), o **candidato da chapa** e o nome. A proposta vence em 7 dias, ou antes se o outro partido se federar com outro. Quem responde é o fundador do partido convidado, e os filiados veem o aviso. Não se propõe entre o 1º e o 2º turno. Cada partido tem no máximo uma federação por eleição e **envia uma proposta por vez**, mas pode **receber várias** e escolher uma. Aceitar uma recusa as outras propostas recebidas e retira a que o partido tinha enviado; os fundadores afetados recebem o aviso.

**Quanto dura.** A federação nasce para uma eleição e vale no Congresso do dia em que se forma até a posse depois da eleição seguinte. Para a eleição depois dessa, os dois renovam ou cada um se federa com outro; a federação combinada de antemão concorre na eleição dela e entra no Congresso na posse. **Sair antes do prazo** desfaz a federação na hora para os dois, e quem saiu fica impedido de se federar na eleição seguinte.

**A chapa.** O partido do candidato é o **líder**: o fundador dele escolhe o vice e as promessas. As promessas do parceiro saem sem custo, e ele não define promessas enquanto a federação disputa.

**A eleição.** As intenções de voto dos dois somam na chapa. Cada partido continua com a própria verba e com as próprias ações de campanha; as ações do parceiro sobem o apoio dele, que entra na soma. Cada partido herda **metade da rejeição** que o parceiro tem em cada grupo de eleitores, calculada na hora da leitura.

**O Congresso.** A barreira (nos votos do país) e a divisão de cadeiras (em cada região) usam a **soma** dos votos da lista. Depois, as cadeiras que a lista ganhou na região se repartem entre os dois partidos pelo mesmo método, sem barreira. A **orientação** da bancada é a do partido com mais cadeiras, ou a do proponente em caso de empate ou se ninguém tem cadeira. O parceiro não orienta, e os deputados dele desobedecem pelo sorteio.

**Partidos do computador.** No fechamento do mês, o computador propõe se, sozinho, ficaria abaixo da barreira: escolhe o partido com mais bandeiras em comum e nenhuma oposta e, no empate, o de mais votos. Responde no dia seguinte e aceita se, sozinho, ficaria abaixo da barreira e tem ao menos uma bandeira em comum e nenhuma oposta. O computador nunca sai de uma federação.

Os avisos de proposta, resposta e saída chegam em tempo real, e o Jornal noticia a formação e a saída.

## O 1º turno

A apuração usa os **votos válidos**: a fatia de cada partido entre os eleitores que escolheram alguém (os indecisos ficam de fora). Ex.: com os partidos A 20, B 10 e C 5 pontos, os válidos são 35, e A tem 20 ÷ 35 = **57%**.

- Passou de **50%** dos válidos: elege-se já no 1º turno, e o 2º turno não acontece.
- Senão, os **dois mais votados** vão ao 2º turno. Empate fica com o partido mais antigo.

Quem governou **dois mandatos seguidos** não pode concorrer de novo.

## O 2º turno

No 2º turno, os eleitores dos partidos eliminados se dividem entre os dois finalistas e uma parte deles não vai a lugar nenhum.

- **Para quem vão.** Em cada grupo, os votos do eliminado se dividem entre os finalistas pela **afinidade menos a rejeição** que o grupo tem com cada um.
- **Quantos ficam indecisos.** Quando os dois finalistas agradam pouco, parte do voto fica indecisa: a fatia é 1 ÷ (1 + (soma ÷ 20)²), em que a soma é a dos saldos dos dois finalistas no grupo. Com soma 20, metade do voto fica indecisa; com 60, 1 em cada 10.
- **O apoio declarado.** O partido eliminado pode **declarar apoio** a um finalista (ou ficar neutro). Os indecisos dele passam a seguir a declaração até metade do que a **confiança** do grupo permite. A confiança é (afinidade − rejeição) ÷ 50, entre 0 e 1. O partido do computador eliminado apoia o finalista de valores mais próximos.
- **A pesquisa entre os turnos** sai toda semana, a partir do dia seguinte ao 1º turno, e o painel mostra a simulação do 2º turno entre os dois finalistas.
- **Doações e contribuições.** Os filiados dos partidos eliminados podem **doar a um finalista** (a favor de quem lidera, ou contra): a doação é pública, sai do patrimônio de quem doa e soma √valor ÷ 64 pontos ao finalista, até a véspera do 2º turno. Os filiados do finalista seguem contribuindo, e o finalista do computador contribui com 50% da verba mensal.
- **No dia.** Entra uma **abstenção**, e vence quem tiver mais votos. O desempate vai para o melhor no 1º turno e, persistindo, para o partido mais antigo.

## A pesquisa e a margem de erro

A **pesquisa de intenção de voto** sai todo dia 1º do mês de campanha. Ela mostra os pontos de cada partido e os **indecisos** de hoje. Ex.: 33, 32 e 23 pontos somam 88 e deixam 12 indecisos; o primeiro tem 33 ÷ 88 = 37,5% dos válidos.

Pesquisa tem **margem de erro**, e o jogo a mostra: o total do país tem margem de ±3 pontos, e cada grupo tem a dele, maior nos grupos pequenos, que têm menos entrevistas (Investidores ±11, Servidores ±10, Empreendedores ±9, Quem depende de auxílio ±8, Aposentados ±7, Trabalhadores com carteira ±5). A margem de cada lugar é calculada logo abaixo.

A margem vale para **cerca de 95 em cada 100 números**: nos outros 5, o real fica fora da faixa, como nas pesquisas de verdade. Ex.: com margem de ±3, 40% na pesquisa costuma ser de 37% a 43% na intenção de voto real. Nas barras de cada grupo, o número nunca sai da faixa do grupo; no total do país e em cada estado, às vezes sai.

Dois partidos estão em **empate técnico** quando as faixas de erro deles se cruzam: a pesquisa não consegue dizer quem lidera. Ex.: com margem de ±3, um partido com 36% e outro com 33% estão empatados tecnicamente (a faixa do primeiro vai de 33% a 39% e a do segundo, de 30% a 36%, e as duas se cruzam). O mapa usa a mesma regra lugar por lugar, com a margem de cada um.

## Por estado e por região

O mapa do Brasil mostra o mesmo eleitorado dividido em **27 estados** e **5 regiões**. Cada estado tem a sua **mistura** dos seis grupos de eleitores: o Piauí tem mais gente que depende de auxílio, São Paulo tem mais investidores. A pesquisa e a apuração do mapa saem dessa mistura, e a soma dos estados fecha com o eleitorado do país.

![O Mapa com o desempenho do POUPA por estado e o painel de São Paulo](/demo/screens/map-lenses.png)

### De onde vem a mistura

Cada grupo parte de um número real por estado, de fontes públicas: o eleitorado de cada estado vem do **TSE** (Tribunal Superior Eleitoral, eleição de 2022); os beneficiários de auxílio, do **Bolsa Família** (abril de 2026, o último mês com recorte por estado); os aposentados, do **INSS** (benefícios emitidos do RGPS); os investidores, da **B3** (dezembro de 2025); e a ocupação das pessoas, do **IBGE** (PNAD Contínua). Como cada fonte tem a sua escala, os números não fecham entre si, e o jogo os ajusta.

### O ajuste proporcional iterativo

Duas somas precisam fechar ao mesmo tempo: **cada estado** soma a fatia dele no eleitorado do país, e **cada grupo** soma o peso dele no país. O ajuste reescala as linhas (estados) e as colunas (grupos), uma depois da outra, até a tabela parar de mudar. Exemplo com 2 estados e 2 grupos:

- O estado A tem 60% do eleitorado e o B tem 40%. O grupo X pesa 50% no país e o Y também.
- Os números brutos são A: X 30 e Y 10; B: X 10 e Y 10.
- **Linhas:** A soma 40 e precisa de 0,6, então vira X 0,45 e Y 0,15; B soma 20 e precisa de 0,4, então vira 0,20 e 0,20.
- **Colunas:** X soma 0,65 e precisa de 0,5, então encolhe para A 0,346 e B 0,154; Y soma 0,35 e precisa de 0,5, então cresce para A 0,214 e B 0,286.
- As linhas deixaram de fechar (A soma 0,56 em vez de 0,6), então a rodada repete. Depois de poucas rodadas a tabela para em A: X 0,364 e Y 0,236; B: X 0,136 e Y 0,264.
- Dividindo pela fatia do estado, a mistura de A é **61% X e 39% Y**, e a de B é **34% X e 66% Y**. A região é a média dos estados dela, pelo tamanho do eleitorado.

### A margem de erro de cada lugar

A pesquisa ouve **4.800 pessoas** no país, repartidas pelo tamanho de cada lugar. Lugar pequeno recebe poucas entrevistas e erra mais. A margem é

> margem = 98 ÷ √(entrevistas do lugar), arredondada e mantida entre ±3 e ±12 pontos

Exemplo: um estado com 4% do eleitorado recebe 192 entrevistas (4% de 4.800); 98 ÷ √192 ≈ 7, então a margem é **±7**. Um líder com 40% e margem ±7 pode ter de 33% a 47%.

### Os estados somam o número do país

O país tem um número só: o do painel da eleição. Cada estado é sorteado dentro da margem dele e depois **ajustado**, para a média dos estados, pesada pelo eleitorado, dar o número do país. Assim o painel, o mapa e a linha do tempo apontam o mesmo líder, e a região é a média dos estados dela.

A diferença é repartida **na proporção da margem**: o estado pequeno, que tem menos entrevistas, se move mais. Exemplo: um partido tem 40% no país e a média dos estados sorteados deu 42%, então faltam −2 pontos. São Paulo (±3) desce cerca de 1 ponto, a Bahia (±5) cerca de 1,6 e o Acre (±12) cerca de 3,8; a média passa a ser 40%. Nenhum partido fica abaixo de zero: onde o desconto passaria disso, ele fica em zero e o resto vai para os outros estados. Os indecisos se ajustam do mesmo jeito, e cada estado continua somando 100%.

Por causa do ajuste, alguns estados terminam fora da margem anunciada: cerca de 4 em cada 100 números, e o desvio é maior nos estados pequenos.

### Empate técnico no mapa

O lugar fica **listrado** quando as faixas de erro do 1º e do 2º se cruzam, ou seja, a diferença entre eles é de **até duas margens do lugar**: a pesquisa não consegue dizer quem lidera. Se a faixa do 3º também alcança a do 1º, o empate é entre três. Ex.: num estado de margem ±4, 41% contra 33% têm diferença de 8 (a faixa do primeiro vai de 37% a 45% e a do segundo, de 29% a 37%), então o estado é listrado; com 42% contra 33%, a diferença é 9, as faixas não se cruzam e o primeiro lidera. Na **apuração não existe margem**: vence quem tem mais voto, e a cor é cheia.

## O Congresso eleito

A mesma eleição escolhe a casa, de **101 cadeiras**, junto com o presidente. A **força** de um partido em cada grupo é a afinidade, mais 1,5 vez a diferença entre a lealdade e a rejeição, mais 0,5 vez a campanha de Congresso (a parte da contribuição que o filiado mandou para lá). Os votos de cada partido somam os seis grupos.

**Cada região elege um número fixo de deputados**, na proporção da Câmara real, de 513 cadeiras:

| Região | Cadeiras |
| --- | --- |
| Sudeste | 35 |
| Nordeste | 30 |
| Sul | 15 |
| Norte | 13 |
| Centro-Oeste | 8 |

Como nenhum estado tem menos de 8 nem mais de 70 deputados, o voto pesa diferente de uma região para outra: o Norte tem 12,7% das cadeiras da Câmara real com 8,1% dos eleitores.

Os votos de quem mora na região, pela mistura de grupos dela, decidem quem fica com as cadeiras de lá, pelo método **D'Hondt**: as cadeiras saem uma por vez, sempre para a maior média de votos por cadeira. A **barreira de 5%** vale sobre os votos do país: quem fica abaixo dela não leva cadeira em região nenhuma, mesmo que passe de 5% numa delas. Quem passa disputa todas as regiões.

Ex.: no Norte, com 13 cadeiras e os partidos A com 50% dos votos da região, B com 30% e C com 20%, A leva 7, B leva 4 e C leva 2. A última cadeira custou 7,14% dos votos (50 ÷ 7, de A), e a primeira que ficou de fora chegou a 6,67% (20 ÷ 3, de C). Ao terminar a apuração, o quadro **Como os votos viram cadeiras** mostra as cadeiras de cada região e a mais disputada: aquela em que a próxima ficou mais perto de entrar.

A casa antes da 1ª eleição, dos partidos do computador, sai da mesma conta.

Um partido fundado no meio do mandato fica **sem cadeira** até a eleição seguinte.

## Partidos do computador

Os três partidos do computador (UPR, MNV e ACI) **sempre estão na disputa**, ao lado dos de jogadores: com 2 jogadores a corrida tem 5 partidos, com 3 jogadores, 6. Cada um recebe o **fundo público** dele, pela mesma conta dos partidos de jogadores, e gasta esse fundo vezes a **dificuldade do computador** definida nas regras da partida: Fácil (0,5×), Médio (1×) ou Difícil (1,5×). Ex.: com o fundo de R$ 8.000, cada partido do computador gasta R$ 4.000 por mês no Fácil, R$ 8.000 no Médio e R$ 12.000 no Difícil.

## Vitória política

No tipo de partida **Política**, a partida acaba na data final e vence o **partido com mais capital político**, e não o critério de vitória escolhido para as demais. Por isso o seletor do critério some quando a Política está marcada, e o modo de jogo fica **individual** (cada jogador compete por seu partido, e não em equipes). O ranking individual continua na tela de resultado, só para informação. A Política só aparece quando a expansão está ligada; desligar a expansão devolve o tipo para Clássica.

### O capital político

O capital político são **pontos que o partido acumula a cada mês fechado** (o último dia útil do mês). Só partidos de jogadores pontuam; o partido do computador não entra no ranking.

| Origem | Pontos | Exemplo |
| --- | --- | --- |
| Cadeiras | 1 por cadeira na casa em exercício (a casa tem 101) | 28 cadeiras = 28 pontos no mês |
| Presidência | A aprovação do governo no fechamento do mês (0 a 100), para o partido do presidente, menos a parte de cada ministério | Aprovação 62 = 62 pontos no mês sem ministério |
| Ministério | 15% da aprovação do mês, para o partido com um [ministério](./governo-congresso-e-impeachment.md#ministério) no fechamento | Aprovação 60 = 9 pontos para o ministro, e o presidente soma 51 |
| Promessas | No balanço do fim do mandato, 100 pontos por promessa cumprida por inteiro, proporcional ao que foi cumprido | 2 inteiras e 1 pela metade = 250 pontos |
| Impeachment | O partido perde metade do que a presidência ou o ministério rendeu a ele naquele mandato | A presidência rendeu 620: perde 310 |

Ex.: um partido com 28 cadeiras governa 12 meses com aprovação média de 60. Nas cadeiras soma 28 × 12 = 336 e na presidência 60 × 12 = 720. Se no balanço cumpriu 2 promessas inteiras e 1 pela metade, ganha mais 250, e fecha o mandato com 336 + 720 + 250 = 1.306 pontos. Com impeachment, perderia 360 (metade de 720) e ficaria com 946.

Os pontos só crescem com o tempo, a não ser pelo impeachment: um mês de governo ruim rende pouco, mas não tira o que já foi somado. Medida aprovada não pontua por si; ela pesa na aprovação, e é a aprovação que vira pontos. Se dois partidos empatam em pontos, vence o que tem **mais cadeiras na casa atual**. Os filiados do partido vencedor vencem juntos, e o patrimônio deles não entra no placar do partido.

# Changelog

Mudanças de cada versão do Simulador Financeiro, da mais nova para a mais antiga.
O número segue o [SemVer](https://semver.org/lang/pt-BR/): a versão maior avisa quando algo
deixa de funcionar para quem atualiza, a menor traz novidade e a de correção conserta bug.

## 5.5.0 Expansão Empresas (29/12/2026)

A expansão Empresas, ligada pelo host no lobby, deixa cada jogador fundar uma empresa em um de quatro setores: varejo, construtora, exportadora e indústria. O dono decide o preço, a produção, a qualidade e as fábricas, vê a prévia do mês antes de salvar e acompanha a conta do mês, da receita ao lucro. A indústria fecha contratos de fornecimento com o varejo e a construtora de outros jogadores. Para crescer, a empresa emite debênture ou abre o capital na bolsa, e os sócios votam em assembleia quem comanda. Sem caixa para as contas ou para a dívida, ela quebra, e o que a liquidação render vai para os credores. O host pode chamar bots empresários, cada um com um estilo. A renda fixa ganha as debêntures das empresas da bolsa: pagam mais que um CDB, têm nota de risco e preço do dia, e podem dar calote, porque não têm FGC. CDB, LCI, LCA e debêntures ficam numa lista só. A gestora, o banco e a empresa ficam juntos em Meus negócios, na barra lateral, e dá para deixar os três prontos no lobby para nascerem no 1º dia, com o capital de cada um. Ofertas públicas reúne as vendas de cotas e de ações dos três. A versão corrige também dezenas de falhas em ordens, prévias e telas com a partida rápida.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionadas a nota de risco, as taxas e o preço do dia da debênture
- Adicionada a conta do mês da empresa, com produção, mercado e estoque
- Adicionadas as telas das debêntures e a nota de risco na página da ação
- Adicionadas as telas da empresa e a expansão Empresas no lobby
- Calibrada a conta da empresa na economia do jogo, com prejuízo nas recessões de cada setor
- Adicionada a empresa de jogador, com fundação, fábricas, plano do mês e quebra
- Adicionadas as debêntures das empresas da bolsa, com nota de crédito, emissão mensal, compra e venda
- Adicionados o calote das debêntures, com a escolha do credor, e a compra pelos bots
- Adicionados os contratos de fornecimento entre empresas, com proposta, entrega do mês e multas
- Adicionados o ranking dos setores e as conquistas de empresa
- Adicionada a aba Contratos da empresa
- Adicionadas as ações da empresa na bolsa, com assembleia e recompra
- Adicionadas as abas Ações e Dívida e a quebra na tela da empresa
- Adicionada a dívida das empresas em debêntures, com o pagamento aos credores na quebra
- Adicionado o bot empresário, com três estilos, e explicadas as empresas na documentação
- Adicionada a compra das debêntures das empresas pelos investidores de fora da sala
- Adicionados o aviso do vencimento da dívida, a reserva da recompra e a conquista Bom pagador
- Adicionados os bots que fundam empresas
- Adicionados os comandos de nota de risco e de calote no console do modo debug
- Unificada a nota de risco no mesmo selo em todas as telas
- Reorganizada a página da empresa nas mesmas abas do banco
- Reunidos CDB, LCI, LCA e debêntures numa lista só na renda fixa
- Reunidas as ofertas públicas de gestora, banco e empresa numa página só
- Reunidos a gestora, o banco e a empresa na preparação do lobby, com taxas e capital
- Reunidos os negócios do jogador na barra lateral, com Fundar negócio e Negócios da sala
- Mostrado o patrimônio na página da empresa de outro jogador
- Levado a Ofertas públicas o aviso de venda de ações de banco e de empresa
- Adicionado o capital inicial da gestora na preparação do lobby
- Trocado o campo do capital dos negócios por um controle deslizante na preparação do lobby

### Correções

- Corrigida a página da empresa que quebrou, com o acerto dos credores e os meses fechados para o dono
- Corrigido o texto do credor da empresa quebrada, com o IR separado do que a liquidação pagou
- Corrigido o fim da partida, que grava as conquistas de todos os jogadores ou nenhuma
- Corrigida a ordem incompleta de uma estratégia, que é recusada em vez de encerrar a partida
- Corrigido o gerador de futuro, que relê o histórico depois de um preço corrigido
- Corrigida a leitura da vida financeira, que espera o pregão em andamento
- Corrigida a fundação de gestora que falha, que deixa o ticker livre
- Corrigido o erro ao iniciar, que vai para o log e fica na janela do executável
- Corrigido o título do mapa, que mostra a data do momento escolhido
- Corrigida a participação estatal que não carrega, que oferece tentar de novo
- Corrigida a escolha do partido no lobby, que acompanha a saída do fundador
- Corrigido o ponto do menu, que acende para toda pendência sem assinar a carteira inteira
- Corrigidos os botões e as telas que não terminavam de carregar com a partida rápida ou a rede lenta
- Corrigida a ordem limitada, que aceitava preço zero ou negativo
- Corrigido o fechamento do mês da empresa, que usa o caixa da recompra em aberto para pagar as contas
- Corrigido o aviso de fim da partida, que chega à sala mesmo quando o último pregão demora
- Corrigido o começo da partida, que não passa por cima de outra nem deixa gravação pela metade
- Corrigida a importação de CSV, que gravava data de 1970 e preço zero quando não entendia a linha
- Corrigida a confirmação nos diálogos de emissão, recompra e venda, que espera a conta do valor digitado
- Corrigidos os avisos de jogadores, backtest e configurações, que valem mesmo com uma leitura em andamento
- Corrigida a unidade do dinheiro abreviado na virada de mil para milhão
- Corrigido o aviso de ação desatualizada, que conta só dias úteis
- Corrigidas a tela de dívida da empresa, que explica a recusa e acompanha o mês, e a do crédito em calote, que mostra o IR
- Corrigidas as prévias da fusão, da captação do banco e da emissão dirigida, que agora batem com o que acontece
- Corrigida a simulação de crédito, que termina e acompanha o pregão com a partida rápida
- Corrigidos o resgate e a venda de títulos, que acompanham o pregão com a partida rápida e vendem tudo pelo preço do dia
- Corrigidas as prévias da empresa e das estratégias, que acompanham o pregão com a partida rápida
- Corrigido o preço combinado da opção, que fica na escolha do jogador e segue à venda até o vencimento
- Corrigido o desfazer parcial da transação, que agora devolve também a memória e descarta os avisos
- Corrigida a conquista dada como salva quando a gravação falhava
- Corrigida a ação do governo que ficava gravada mesmo sem ter sido aplicada
- Corrigida a importação que podia misturar duas moedas no histórico depois de uma falha
- Corrigida a ordem que prendia dinheiro ou ações quando falhava no meio da execução
- Corrigido o ganho das conquistas de compra com margem e venda a descoberto depois de transferência ou fusão
- Corrigidas as ações do governo na estatal importada, que agora acompanham o desdobramento
- Corrigida a pesquisa eleitoral, que agora aponta o mesmo líder no painel e no mapa
- Corrigidas as alíquotas do imposto na tela, que agora vêm do servidor e dizem quanto do lucro paga em cada uma
- Corrigidas as ordens que travavam o livro, derrubavam a partida ou falhavam no meio
- Corrigida a sessão com cookie inválido, que agora ganha um novo
- Corrigidas as reservas de ordens abertas na queda da partida e na exclusão da conta
- Corrigida a gravação das preferências, que não altera mais os dados do perfil
- Corrigida a recusa do CSV fora do formato, que agora diz o que arrumar
- Limitado o tamanho dos envios ao servidor
- Corrigida a venda alavancada de ações próprias, que derrubava a partida
- Corrigida a atualização do CDI quando o Banco Central responde sem os valores
- Corrigida a importação de pregão ainda sem preços e avisada a falta de pregão novo no Yahoo
- Corrigida a taxa da debênture na Carteira, que aparecia como parte do CDI
- Corrigida a frase de quem já comanda uma gestora em Fundar negócio
- Corrigidos o seletor de Ofertas públicas que mudava de linha e a borda dobrada de Negócios da sala

### Desempenho

- Reduzido o trabalho de cada pregão, que monta a carteira só para quem está numa tela que a mostra

## 5.4.0 Expansão Banco (28/12/2026)

A expansão Banco, ligada pelo host no lobby, deixa cada jogador fundar um banco, captar com CDB, LCI e LCA e emprestar ao público e a quem joga. O dono escolhe para quem emprestar, da nota AAA à CCC, em três linhas de crédito, quanto cobrar acima ou abaixo do mercado, quanto pagar nos títulos e quanta folga de capital guardar. A Basileia mostra o quanto o banco aguenta perder: abaixo do mínimo de 10,5% ele para de emprestar, o público corre para sacar e o banco pode quebrar, com o FGC pagando até R$ 250 mil a cada um que aplicou. A aba Resultado mostra a conta do lucro parte por parte e, mês a mês, o juro que o banco cobra e o que ele paga. Se for preciso, o dono pausa o crédito ou a captação. O dono pode abrir o capital, e a ação passa a ser negociada na bolsa: o banco emite e recompra ações, e quem junta votos toma o comando em assembleia. Sala com menos de 4 participantes conta como se tivesse 4, e o banco cresce também em partida solo. O ranking de crédito põe os bancos da sala ao lado dos grandes bancos do Brasil, e o host pode chamar bots banqueiros, cada um com um estilo. O Como jogar ganha a trilha Bancos, com cenas animadas sobre o lucro, a Basileia, as notas de crédito e a corrida para sacar. As conquistas ganham ícones novos, e chegam as do banco, das opções e dos futuros.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Revisados os ícones das conquistas e das expansões
- Adicionada a expansão Banco, com captação, crédito ao público e Basileia
- Adicionadas a quebra de banco, a corrida para sacar e o pagamento do FGC
- Adicionados o ranking de crédito com os bancões e as conquistas do Banco, de opções e de futuros
- Adicionado o empréstimo do banco a jogadores e gestoras, com desconto, limites e reserva de caixa
- Adicionados os bancos de bots, com a regra do lobby, a política do banqueiro e a compra de títulos de banco pelos bots
- Adicionadas as ações do banco na bolsa, com abertura de capital, emissão, recompra e assembleia de troca de dono
- Adicionados os estilos dos bots banqueiros, com a abertura de capital, a emissão anual e a tomada do banco por um jogador
- Adicionada a trilha Bancos no Como jogar, com lucro, Basileia, notas de crédito e corrida para sacar
- Redesenhada a tela Banco, com juro do banco, crédito numa tabela só e empréstimo de jogador como o do público
- Adicionado o mercado mínimo de 4 participantes para o banco de uma sala pequena
- Adicionados ao Resultado do banco o juro cobrado e pago mês a mês e a conta do lucro parte por parte
- Adicionadas as pausas do crédito e da captação do banco

### Correções

- Corrigido o voto do co-gestor na troca de gestor, que agora vale como o de qualquer cotista
- Corrigido o banco sem captação, que quebrava na virada do mês por falta de caixa para o imposto
- Corrigido o comando de debug que encerra a quarentena, que ignorava quem perdeu o banco
- Corrigidos os avisos de controle, Basileia, preferência e salário do presidente nas telas de ações e do governo
- Corrigido o período das votações anteriores, que misturava dois formatos de data
- Corrigido o aviso do que segura o crédito do banco, que culpava a procura por qualquer sobra
- Corrigidos a lista da Renda fixa, as dicas dos gráficos, o captado por título e o aviso de ticker repetido
- Corrigida a exclusão de partida salva, que podia falhar conforme a ordem em que o banco apagava as manchetes
- Corrigido o link pela internet, que podia ficar em "baixando" na tela já estando no ar

## 5.3.0 Jogo pela internet (26/12/2026)

O host chama amigos de fora de casa por um link: um clique no lobby gera o endereço, e quem o recebe abre a sala no navegador, sem instalar nada e sem mexer no roteador. O endereço da rede local e o link da internet ficam lado a lado na faixa Convide, e o mesmo convite aparece em Configurações. Se o link cair, o host recebe o aviso e gera outro, e o amigo que perde a conexão vê na tela que saiu da sala. Quem volta pelo link novo recupera o próprio lugar, com a carteira, as ordens e a estratégia. O host também pode promover um jogador, que passa a editar as regras, iniciar e encerrar a partida, cuidar da sala e importar dados até o jogo ser fechado; o jogador vê na hora o que passou a poder fazer. O host só entra como host pelo próprio computador. O programa que cria o link, o cloudflared, é baixado no primeiro uso. Com a sala aberta para a internet, o servidor passa a responder só pelos endereços do jogo, e a partida, as estatísticas e a Central de dados só aparecem para quem entrou com um nickname.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionadas as permissões por papel, com o host promovendo jogadores na sala
- Adicionado o link pela internet para jogar com amigos de fora da rede
- Adicionado o aviso de promoção na tela do jogador, com o que ele passa a poder fazer
- Simplificado o convite da sala, numa linha no lobby e num cartão em Configurações
- Adicionado o aviso de sem conexão com a sala

### Correções

- Corrigida a tela de Configurações, que ficava sem carregar depois do login
- Mantida a identidade do jogador que recupera a conta em outro navegador, com as ordens e a estratégia
- Corrigida a importação de dados dos scripts da demonstração e das telas, que agora entram como host
- Corrigida a edição das regras por duas pessoas ao mesmo tempo, que regravava sem parar
- Restringido o servidor aos endereços conhecidos do jogo e o tempo real à própria página
- Bloqueadas as ações de profissão de quem foi eliminado
- Restringidas a quem joga ou tem conta as leituras da partida, das estatísticas e da Central de dados, e a velocidade às opções da tela
- Incluídos no registro do servidor os avisos da biblioteca do tempo real

## 5.2.0 Vida e Carreira (26/12/2026)

A vida e a profissão deixam de ser só do Viver de renda: a expansão Vida e profissão liga salário, despesas, imprevistos e 13º em qualquer tipo de partida, e sala nova já abre com uma profissão por jogador. Chegam as opções e os contratos futuros, numa regra da sala que começa desligada, com compra de call e put, venda coberta e descoberta e minicontratos de índice e de dólar com ajuste diário. A aba Opções mostra a conta de cada final do vencimento, com um gráfico que diz por extenso o resultado em cada preço, o Extrato traz o código de cada opção e contrato, e o Como jogar ganha quatro tópicos com a mesma conta à vista. A gestora passa a operar com margem e vendida, conforme o tipo de risco dela, pode quebrar, capta de investidores com dinheiro limitado e ganha as abas de resultado e carteira, com o retorno contra o CDI. O Público das emissões mostra, antes mesmo de abrir a oferta, quanto desse dinheiro ela alcança e o que atrai ou afasta cada público: quanto mais o tipo deixa alavancar, menos gente que busca renda compra dela. Antes de uma votação, a gestora diz como os bots e o formador de mercado votariam hoje. Três partidas guiadas novas ensinam jogando: fundar um partido e vencer a eleição, governar o país até a reeleição e abrir uma gestora. O catálogo de padrões de vela sobe para 32, e o gráfico mostra só os principais, com a confiabilidade dos livros e a comparação com um dia qualquer da mesma ação. O resultado da eleição e o do impeachment saem numa edição extra do jornal, o menu separa as páginas de cada expansão e o lobby mostra as novidades de cada versão.

Quem jogava o Viver de renda segue com a expansão Vida e profissão ligada; as outras partidas salvas seguem sem ela e sem opções e futuros.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionado o Tesouro Selic na renda fixa automática e no rebalanceamento
- Adicionada a oscilação diária da cota de gestora em volta do patrimônio, com o prêmio do desempenho na média do último mês
- Ampliado o catálogo de padrões de vela para 32, com as velas de indecisão à parte e acesso direto no gráfico, no lobby e no Como jogar
- Adicionada a janela central de busca na documentação
- Adicionados os cartões dos termos nas conquistas, o topo alinhado e o comando que as apaga no modo debug
- Adicionado o destaque que conduz a primeira partida guiada do começo ao fim
- Ajustados os tutoriais de renda fixa, crédito, gestora, CLT e Auxílio
- Refeita a cena Como ler as médias móveis com a compra, a venda e o preço de lado
- Refeito O primeiro emprego como A carreira do Recém-formado, da formatura ao doutorado
- Refeito o resultado da eleição e do impeachment como edição extra do jornal
- Juntados os dois tópicos de médias móveis num só, com a cena que ensina a ler
- Refeito o cartão Medidas a caminho, com o voto do partido na própria linha
- Adicionado o limite do dinheiro dos investidores na emissão de cotas das gestoras
- Adicionados os públicos de renda e de crescimento na emissão de cotas das gestoras
- Adicionados o resultado por ano, a história do preço e a troca de política na tela da estatal
- Refeitos os tutoriais de fundamentos com a conta narrada na cena
- Refeitos os tutoriais de operações com o livro, o stop e o alvo narrados na cena
- Refeitos os tutoriais de operar alavancado com o dinheiro andando na cena
- Refeitas as cenas de IR e IOF, quitar antes, juro real e marcação a mercado do Como jogar
- Refeitos os tutoriais dos indicadores técnicos com acerto e erro na cena
- Refeitos os tutoriais de análise da carteira e retirado o de setores
- Refeitos os tutoriais das gestoras, com administração e fusão em tópicos próprios
- Adicionadas as cotas de gestoras às regras de escolha de ativos das estratégias
- Adicionadas a compra com margem, a venda a descoberto e a quebra das gestoras
- Adicionada a partida guiada da eleição, da fundação do partido até a posse
- Adicionada a partida guiada "Governe o país", da posse até a reeleição
- Adicionadas à gestora as abas de resultado e carteira, com o retorno contra o CDI
- Juntados os padrões de vela num botão só, mostrada em porcentagem a chance de a medida passar e igualados os cartões do lobby
- Adicionadas as novidades de cada versão no lobby
- Adicionada a expansão Vida e profissão, com 13º salário, em qualquer tipo de partida
- Adicionadas as regras de opções e contratos futuros à partida
- Adicionada a partida guiada da gestora
- Adicionadas as telas de opções e contratos futuros
- Adicionadas ao Como jogar as animações de opções e contratos futuros
- Refeita a cena de proteger as ações com uma put, com a conta de cada final à vista
- Padronizadas as cenas de opções e futuros do Como jogar, com a conta de cada final no lugar dos gráficos lado a lado
- Colocada uma profissão por jogador como o modo de salário padrão de sala nova
- Adicionados os saltos de quantidade com Shift e Ctrl em opções e futuros
- Mostrado na gestora o público das emissões ao mover a parte distribuída, o preço no ranking no gráfico e a conta do dinheiro dos investidores
- Mostrados no gráfico só os padrões de vela principais, sem sobrepor, com a confiabilidade dos livros e a comparação com um dia qualquer
- Refeita a aba Opções com a conta de cada final à vista, o ponto do lucro no gráfico e as posições abertas no alto
- Padronizada a aba Opções e futuros da carteira, com as encerradas onde se opera, quanto o caixa aguenta nos futuros e a origem própria nas estatísticas
- Adicionado o custo de poder alavancar mais ao tipo de risco da gestora, que agrada menos quem busca renda
- Explicados os eixos do gráfico de resultado das opções, com o final escolhido pelo mouse dito por extenso
- Separadas no menu as páginas de cada expansão
- Exibido no extrato e nos avisos o código das opções e dos contratos futuros
- Avisado antes da votação como os bots e o formador de mercado votariam hoje
- Explicado no Como jogar que a opção paga a diferença em dinheiro, sem trocar as ações
- Dividido em quatro grupos o dinheiro dos investidores das gestoras, com a rosca do que cada tipo alcança
- Exibido o público das emissões também na gestora que ainda não foi ao mercado

### Correções

- Corrigidos os textos, os totais e os avisos da economia, do lobby, das conquistas e dos tutoriais
- Corrigidos o rendimento e a conversão das cotas do Fundo Soberano na fusão de gestoras
- Corrigido o valor da cota da gestora enquanto uma ordem dela espera no livro
- Corrigida a fatia do patrimônio na prévia da ordem alavancada
- Corrigido o aviso de compra da ordem limitada que ficou esperando
- Corrigidos os textos da campanha, que é paga pelo caixa do partido
- Corrigida a partida que parava no 3º pregão da cota de uma gestora nova, com a tela da cota aberta
- Corrigidos o texto repetido no fim das partidas guiadas, o contorno duplicado no campo em foco e a mensagem de falha do tutorial
- Corrigido o andamento das animações do Como jogar, que seguiam com a barra parada
- Trocada a cor da expansão Vida e profissão, que se confundia com a do Governo
- Corrigido o volume negociado, que somava as cotas recebidas na fundação da gestora
- Corrigidos na carteira o gráfico de proventos, que invadia a lista ao lado, e o texto da rosca, que passava por cima do anel
- Reunido num lugar só o botão de operar a carteira da gestora

### Desempenho

- Acelerada a gravação das partidas guiadas

## 5.1.0 Ensino (23/12/2026)

O Como jogar passa a ensinar o jogo em trilhas: tópicos de conceito sobre investir, a boleta, a renda variável e a fixa, o crédito, os fundos, a profissão, o governo e a economia, os indicadores técnicos e os padrões de vela, com as animações refeitas, passo a passo de ordem limitada, de operar alavancado e de pegar crédito, e a partida guiada, o primeiro tutorial jogável. O clique no ⓘ abre o tópico da tela. Os conceitos de economia, como juro real, curva de Phillips e prêmio de risco, aparecem nomeados nas telas, num cartão que mostra o número da partida e leva à página de cada um na documentação. Chegam o catálogo de padrões de vela em cartas, com a página de cada padrão e o atalho no gráfico, e o catálogo de conquistas refeito, com as categorias Carreira, Governo e Gestoras. O lobby ganha a intensidade do governo, que multiplica o efeito das medidas na economia, e cada setor passa a poder ter alíquota própria. A documentação se reorganiza por tipo de leitor, e a demonstração e o README mostram o jogo de hoje.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Revisto o palco das animações do Como jogar
- Adicionados os tópicos de conceito do Como jogar: médias móveis, corte de perdas forçado, nota de risco e correlação
- Adicionados a margem e a venda a descoberto na dívida da nota de risco
- Adicionada a partida guiada com o primeiro tutorial jogável
- Adicionadas as trilhas na lista do Como jogar
- Adicionados o conceito de ordem a mercado e limitada e o passo a passo da limitada
- Separadas as médias móveis em o que é e como ler
- Adicionado o botão de sair da partida guiada a qualquer momento
- Adicionada a trilha de operar alavancado no Como jogar, com a compra com margem e a venda a descoberto passo a passo
- Adicionado o clique no ⓘ que abre o Como jogar no tópico, com a dica curta no mouse
- Adicionado o passo a passo de pegar crédito ao Como jogar
- Adicionados os tópicos de fundamentos de investir ao Como jogar
- Adicionados os tópicos de conceito da boleta e da renda variável ao Como jogar
- Adicionados os tópicos de conceito das estatísticas e do backtest ao Como jogar
- Adicionados os tópicos de conceito da carteira, do crédito, da renda fixa, do Tesouro e dos fundos ao Como jogar
- Adicionados os tópicos de conceito do governo, da eleição e da economia ao Como jogar
- Adicionados os tópicos de conceito da profissão ao Como jogar
- Adicionado o tópico Aplicar em renda fixa ao Como jogar, com o resgate cedo e o de um ano
- Adicionados ao Como jogar os tópicos dos indicadores técnicos, do Resumo técnico e de como ler um padrão de vela
- Adicionado o catálogo de padrões de vela, em cartas, com a página de cada padrão e o atalho no gráfico e no desafio da vela
- Redesenhado o aviso de conquista desbloqueada, com selo por categoria, meta alcançada, atalho que marca as conquistas na lista e comando de console para desbloquear uma conquista
- Adicionada a alíquota própria do setor numa régua de 0% à geral mais 20 pontos, com benefício fiscal abaixo da geral
- Separado o aviso de bom e ruim dos conceitos do Como jogar em dois avisos, um verde e um vermelho
- Refeito o catálogo de conquistas, com 84 conquistas, as categorias Carreira, Governo e Gestoras e a tela de Conquistas em seções por categoria
- Refeitas as animações da renda fixa e do Tesouro no Como jogar, com o termômetro do prêmio de risco, o relógio do título sobre a boleta e números que contam
- Adicionada a intensidade do governo no lobby, que multiplica o efeito das medidas na economia e tira as conquistas fora do Real
- Refeitas as animações dos Fundamentos no Como jogar, com os quatro lugares para investir lado a lado, os selos do risco, os quadrados da diversificação, o cheque especial da liquidez e os ritmos da meta
- Refeitas as animações da Renda variável no Como jogar, com o preço médio ponderado, o gatilho na mínima do pregão, o alvo e a proteção em par, o Fibonacci em reais, o corte forçado na abertura, a leitura do martelo e os proventos no calendário, e separados os rótulos do Resumo técnico
- Refeitas as animações do Crédito no Como jogar, com as parcelas em colunas, a comparação entre 24 e 48 vezes, o contracheque do consignado e o atraso contra o cheque especial
- Refeitas as animações de Fundos no Como jogar, com o tanque das taxas, o ágio, os rendimentos, a emissão de cotas e o controle da gestora
- Refeitas as animações de Governo e economia no Como jogar, da Selic e do dólar à eleição, às estatais e à base no Congresso
- Refeitas as animações de Sua profissão no Como jogar, da renda e dos riscos à carreira, aos imóveis e à previdência
- Refeitas as animações da Análise no Como jogar, com o giro da carteira e o custo de impacto em tópicos separados
- Adicionadas onze cenas à demonstração, da eleição no mapa à partida guiada
- Adicionado no Como jogar o botão que abre o catálogo de padrões de vela
- Adicionadas à demonstração as telas que faltavam para ilustrar as páginas da documentação
- Adicionados os conceitos de economia à documentação e nomeados nas telas, com o número da partida

### Correções

- Ajustados o gráfico da dívida e o OpenAPI às dependências atualizadas
- Corrigido o cursor dos passo a passo do Como jogar para andar em reta e digitar a quantidade no passo certo
- Corrigida a chamada de margem para vender ao preço da abertura
- Corrigida a tela da ação na partida guiada, que abria com erro na estatal
- Corrigidos o motivo da recusa do CDB à vista e as leituras recusadas ao sair da partida guiada
- Corrigidas a rolagem lateral da lista do Como jogar e o aperto das ferramentas de fora da partida, agora em duas linhas de três
- Corrigidos os números dos exemplos de marca d'água, risco e retorno, juro real, marcação a mercado, emendas, pesquisas, captação, placar e afinidade
- Trocado o botão do catálogo na lista de padrões pelo botão do design system e corrigidos dois comentários
- Corrigida a rolagem lateral da aba Geral das Estatísticas com o painel de objetivos aberto, com o topo do relatório seguindo a largura do cartão
- Corrigidos o Como jogar e o governo do playtest de 21/12, com juros compostos ano a ano, gráficos de linha que sumiam, margem e venda a descoberto que não abriam, destaque duplo da ordem limitada, sorteio pela nota sem contorno e valor do gasto depois do setor
- Corrigidos os textos do jogo que divergiam das regras, liberada a aquisição hostil em equipes, pedida confirmação para desligar o automático e padronizada a grafia Selic
- Corrigido o CDB da casa, que passa a acompanhar o prêmio de risco do Tesouro, e o aviso de tetos cheios do Bancário
- Corrigido o aviso do empréstimo, que nega a venda automática de renda fixa, e o patrimônio do exemplo de retorno da carteira
- Corrigida a previsão da votação do Congresso, que mostra os votos prováveis e a chance de passar, inclusive para o líder de uma federação
- Corrigido o empate técnico das pesquisas, que vai até duas margens de erro no cartão e no mapa
- Corrigida a dívida ao fundar uma estatal, que é o porte inteiro, e o rendimento desde a fundação, contado sobre esse custo
- Corrigida a queda da partida quando o relatório da casa sorteava uma ação de poucos centavos
- Corrigidos a chance de demissão e o gasto com saúde nas dicas da profissão, e a previdência convertida e o Comissionado na documentação
- Corrigida a explicação do impacto de preço nas dicas e na documentação, que vale nos pregões seguintes
- Corrigido o download do Fed Funds, que o FRED recusava
- Corrigida a boleta da partida guiada, que acusava erro enquanto a ordem era digitada
- Corrigida a aba Retrospectivas, que vinha vazia ou com a retrospectiva de outro jogador
- Corrigida a explicação do par mais parecido na correlação, que dizia ser quase a mesma aposta com qualquer valor
- Corrigida a tolerância da meta de inflação de 2005

### Desempenho

- Gravada só a cena pedida da demonstração, sem passar pelas anteriores, e gerados os GIFs em paralelo

## 5.0.0 Futuros e estratégias (19/12/2026)

O backtest passa a rodar muitos futuros de uma vez, com o 100% CDI como régua, o consolidado parcial enquanto a rodada anda, a escolha de quantos processos usar com a estimativa de memória e o rodar de novo com a mesma configuração. Daí nasce o catálogo de presets das estratégias: cada preset tem uma nota medida contra o CDI, com a faixa de 95%, e um nível de Fácil a Lendário, e os bots da sala se escolhem pelo nível ou pela nota. Chegam as estratégias Bandas de Bollinger, Termômetro do mercado e Dividendos e a Renda fixa no lugar do 100% CDI. Na Renda variável, a ordem OCO põe alvo e proteção na posição, em reais ou em porcentagem sobre o preço médio, já na própria ordem de compra ou de venda a descoberto, e o gráfico mostra as linhas das ordens e da posição; a chamada de margem passa a zerar a posição inteira. O jornal ganha os rumores antecipados, a Central de dados importa várias ações de uma vez e busca na aba Ativos, e as medidas do governo se propõem arrastando uma barra.

As partidas salvas e os ativos importados da 4.x não passam para a 5.0: o banco antigo vai inteiro para um backup, o app recria um vazio e os ativos se importam de novo. O `config.toml` continua valendo.

**Atenção, esta versão quebra a compatibilidade:** algo que funcionava deixa de funcionar para quem atualiza.

### Quebras

- Removida a leitura tolerante de dado gravado pelas versões anteriores
- Recomeçada a linha de migrations na 5.0


### Novidades

- Adicionados ao banco os CHECKs de faixa e de par e a partida nas chaves da fusão de gestoras
- Adicionados nome e ticker sorteados ao fundar uma estatal
- Adicionada a rodada de muitos futuros no backtest, com o 100% CDI como régua
- Adicionada a regra de escolha das ações dos bots
- Adicionadas as estratégias Bandas de Bollinger, Termômetro do mercado e Dividendos
- Adicionada a Renda fixa no lugar do 100% CDI e ampliadas as metas do rebalanceamento
- Adicionados o catálogo de presets das estratégias e a busca dos melhores parâmetros nos futuros de treino
- Adicionadas a quantidade de ações do comprar e segurar e a recusa da renda fixa sem oferta diária na busca dos presets
- Adicionadas a folga de 2% na alavancagem dos bots e a busca dos presets salva e retomável
- Ancorada a taxa longa do Tesouro num juro real de longo prazo
- Gerado o futuro de cada ação com metade da vantagem sobre as outras ações
- Adicionadas a nota pela média geométrica, a recalibração a partir do salvo e a temperatura na busca de presets
- Adicionada a importação de várias ações de uma vez pela Central de dados
- Adicionados os rumores antecipados no jornal da partida
- Adicionada a ordem OCO, com alvo e proteção da posição
- Adicionada a exclusão de regras de ação na busca de presets
- Adicionada a ordem OCO para recomprar a venda a descoberto
- Adicionadas as linhas das ordens e da posição no gráfico do ativo
- Adicionados ao catálogo os presets afinados pela busca
- Adicionados governo e gestoras de bots na rodada de medição dos níveis
- Adicionadas estatais fundadas no primeiro pregão da rodada de medição com governo
- Adicionados ao catálogo o nível e a nota medidos de cada preset e os presets de giro alto
- Adicionada ao catálogo a faixa de 95% da nota de cada preset
- Adicionados à tela dos bots os presets com nível e nota e o sorteio pelo nível ou pela nota
- Adicionados os níveis Muito difícil e Lendário aos presets dos bots
- Adicionado o consolidado parcial enquanto a rodada de futuros roda
- Adicionado o rodar de novo com a configuração da rodada de futuros
- Adicionada a escolha de processos da rodada de futuros com a estimativa de memória
- Recolhidos os itens da Vida real nas regras da partida
- Adicionadas a busca na aba Ativos e as pílulas dos códigos do lote
- Adicionados o alvo e a proteção em porcentagem sobre o preço médio
- Adicionados o alvo e a proteção na própria ordem de compra e de venda a descoberto
- Adicionadas as barras de alíquota e de pontos nas medidas do governo
- Redesenhadas a escolha de nível e de nota dos bots e o nível na sala

### Correções

- Corrigido o nome da partida de rascunho do profile:match
- Corrigidas as ofertas de banco que fugiam da semente da partida
- Corrigida a nota de crédito do backtest que lia o histórico sem os últimos pregões
- Corrigidos os bots do backtest que perdiam o primeiro pregão
- Corrigido o preço-alvo negativo da recomendação de venda da casa
- Gravado o pregão numa transação só, com os avisos saindo depois do commit
- Corrigidos o prazo do acordo da base, a boleta e a cor do Fundo Soberano
- Corrigida a medição do backtest para ler o patrimônio só no fechamento e contar até o ranking gravado
- Corrigido o teste do console que lia o extrato pelo id da conta no lugar do id do jogador
- Corrigida a chamada de margem para fechar a operação alavancada inteira na abertura seguinte
- Corrigida a tipagem do consolidado parcial da rodada de futuros
- Corrigidos o formulário dos bots, os chips e o cabeçalho do consolidado dos futuros
- Corrigidos a configuração repetida no diálogo de bot, a barra da aba Ativos, o gráfico que não encolhia e o resumo técnico em tela menor

### Desempenho

- Acelerada a aba Composição com uma leitura dos fechamentos por partida e dia
- Lida só a parte da série diária que cada tela de Estatísticas usa
- Guardados os participantes da partida no motor em vez de relê-los do banco a cada pregão
- Guardado o efeito do governo de cada dia passado na janela de preços das estratégias
- Atualizados os indicadores das estratégias um pregão por vez em vez de refeitos sobre a janela inteira
- Guardado o imposto dos meses fechados no motor em vez de reler o histórico inteiro a cada pregão
- Guardado o valor justo das estatais por mês fechado e adicionada a espera de 300 ms na prévia da medida
- Gravada a classificação da partida a cada pregão em vez de montar o relatório Geral na lista de partidas
- Trocado o TRUNCATE do reset dos testes por DELETE e ajustado o pytest para 6 workers
- Reescrita a consulta do extrato para o saldo não comparar cada linha com todas as outras
- Trocada a gravação dos eventos e dos snapshots por COPY
- Montado o livro de ofertas só quando alguém o assina
- Guardado em memória o id do título de renda fixa durante a partida
- Lido da memória o histórico patrimonial que o crédito confere a cada mês
- Lidos da memória os eventos de ações que o imposto de renda soma
- Gravados os eventos e os snapshots do backtest só no fim
- Anualizados uma vez por dia o CDI e o Ibovespa da nota
- Lidas uma vez por contexto as cotações da renda fixa do robô
- Acelerada a rodada de muitos futuros com vários processos e menos trabalho por pregão
- Repartidos entre processos os futuros do script da rodada de muitos futuros
- Lido da memória o futuro da rodada de muitos futuros e acelerados a marcação e a liquidez

## 4.4.0 Mesa do trader (09/12/2026)

A Renda variável vira uma mesa de operação. O gráfico de ações abre em tela cheia com ferramentas de desenho (tendência, horizontal, canal, retângulo, Fibonacci, texto e régua, com ímã nas velas), padrões de vela, indicadores, comparação com outro ativo e as notícias do ativo como selos no dia em que saíram. A boleta ganha a ordem com gatilho (stop), a compra com margem e a venda a descoberto, com o resultado, o encerramento e a chamada de margem na tela, e as ações da carteira podem ser emprestadas por posição. O rebalanceamento passa a seguir uma meta com vários ativos e um limite de desbalanceamento, e o novo extrato de caixa mostra cada entrada e saída com filtros por período, tipo e ativo. A lista de ações aguenta muitas ações e ganha uma coluna de filtros com contagens. Nas gestoras, os proventos e as taxas passam a seguir a regra real: o mesmo valor por cota para todos os cotistas, o Mercado inclusive, e as taxas sobre o patrimônio inteiro.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionadas a ordem stop e a validade na boleta
- Adicionado o rebalanceamento com vários alvos e o limite de desbalanceamento da carteira
- Adicionadas a venda a descoberto e a compra com margem
- Adicionado o gráfico de ações em tela cheia com ferramentas de trader
- Adicionadas as notícias do ativo como selos no gráfico de preço
- Adicionado o extrato de caixa com filtros por período, tipo e ativo
- Adicionado o empréstimo das ações por posição, com devolução no pregão seguinte
- Adicionada a boleta com gatilho e margem em chaves, sem a seção Avançado e sem validade
- Redesenhada a tela cheia do gráfico, com ferramentas em coluna e o atalho Máx
- Adicionados o resultado, o encerramento e a chamada da venda a descoberto no backend
- Adicionados o encerramento, o resultado e a chamada da venda a descoberto na tela
- Reorganizada a tabela de ações da Carteira com a coluna Empréstimo e os proventos
- Refeita a tela cheia do gráfico com a grade da altura da janela, as camadas de padrões e indicadores e a boleta chapada
- Adicionada a coluna de filtros ao lado da lista de ações, com contagens, limpar filtros e preço curto

### Correções

- Corrigida a curva de retorno do painel da estratégia, que lia outra carteira a partir da segunda partida
- Corrigida a importação que falhava quando o dividendo real caía no dia de um dividendo gerado
- Corrigidos o cabeçalho do gráfico de preço, os toasts de erro, o segmento da classificação, o seletor de mês e ano do calendário e o catálogo do console
- Avisada a sala quando a Central de dados muda, para cada jogador reler a tela
- Corrigida a estatal não fundada que voltava a ser tentada depois de recarregar a partida
- Corrigido o Fundo Soberano que não achava empresa elegível
- Corrigidos o recuo cobrado da promessa de setor mantida e a prévia das promessas com a rejeição errada
- Corrigida a primeira eleição que ficava fora da janela da partida
- Corrigido o rebalanceamento por meta que aplicava o caixa aos pedaços
- Corrigidos os dados do tutorial sem os campos do empréstimo de ações
- Corrigidas as retrospectivas, o link do extrato e as notícias no gráfico
- Corrigida a recompra que não usava o dinheiro da garantia
- Corrigidos o saldo e as datas do extrato, a dica da boleta, o ⓘ do FGTS e o histórico do Locador
- Corrigida a assinatura do dublê do caixa no teste da cobertura automática
- Corrigidas a recompra e a compra com margem que não usavam o dinheiro da garantia
- Corrigidas a reserva da venda pendente depois de sair e entrar e a conta da gestora nas estratégias e no crédito
- Corrigido o extrato que repetia ou perdia linha quando um pregão passava entre as páginas
- Corrigidos os proventos e as taxas da gestora para contar todas as cotas, as do Mercado inclusive
- Corrigidos o gráfico em tela cheia, o vão abaixo da faixa do jornal, o preço da cota no gráfico e a dica ⓘ
- Corrigida a rolagem lateral da tabela de ofertas da renda fixa a 1366 px, com a tabela compacta, o nome quebrando em duas linhas e as linhas fixas sem os textos repetidos
- Corrigida a quebra de linha da barra de filtros da renda fixa a 1366 px, com o tipo de título num select
- Corrigida a ferramenta Texto do gráfico em tela cheia, que perdia o campo no clique

### Desempenho

- Virtualizadas as linhas da lista de ações, que deixa de pesar com muitas ações
- Aberta a tela de resultado sem esperar a lista de partidas e gravado o resultado ao fim da partida
- Evitado o INSERT repetido do aporte do Fundo Soberano a cada pregão

## 4.3.0 Profissões (01/12/2026)

Cada profissão ganha uma mecânica própria ligada à economia da partida, como as classes de um RPG: o Locador compra e vende imóveis que podem ficar vagos, o Exportador escolhe quanto exporta e trava o câmbio, o Empreendedor reinveste o lucro, o Aposentado decide a previdência, o Recém-formado sobe a escada acadêmica, o Corretor recebe o relatório da casa e a comissão do volume da sala, e cada uma das outras tem a sua. Chega o Administrador, que troca de setor seguindo a economia, e qualquer jogador pode trocar de profissão no meio da partida. A página Profissão mostra a renda, a mecânica e o que a economia está fazendo com ela. Os bots passam a jogar a profissão com uma política razoável, as estratégias ganham crédito, e o modo debug ganha comandos de trapaça e o console com autocompletar. As profissões foram calibradas contra o poupador da sala, em partidas de 5 a 26 anos, para que nenhuma seja sempre a melhor nem sempre a pior. Nas gestoras, os bots cotistas e o Mercado votam o aumento de taxa e compram a sobra da emissão pelo desempenho e pelo ágio, e a página Estratégias passa a operar a conta ativa, inclusive a gestora. O dia da partida também ficou mais rápido com gestoras e bots.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionado o voto dos bots cotistas e do Mercado no aumento de taxa
- Adicionada a compra da sobra da emissão pelo Mercado e pelos bots conforme o desempenho e o ágio
- Adicionada a página Estratégias operando a conta ativa, inclusive a gestora
- Adicionada a base das mecânicas de profissão, com estado por jogador, política dos bots e troca no meio da partida
- Adicionadas as séries do preço de imóvel, do IGP-M e da TR, com futuro gerado e fonte na Central
- Adicionados o FGTS e a hora extra do CLT, com o saldo travado no patrimônio, na carteira e no histórico
- Adicionado o consignado do Servidor, com a parcela descontada do salário, a margem de 35% e a política dos bots
- Adicionado o CDB da casa do Bancário, com 1, 2 e 3 anos a 1 ponto acima do Tesouro prefixado, o teto de 1 salário e a política dos bots
- Adicionada a página Profissão, com os indicadores que mexem na renda, os blocos do CLT, do Servidor e do Bancário, o consignado na Crédito e o patrimônio travado na Carteira
- Adicionada a trava de câmbio e o mix de exportação do Exportador, com o bloco na página Profissão
- Adicionada a tabela de preços do Autônomo, com a referência do mercado corrigida pelo IPCA e o bloco na página Profissão
- Adicionado o reinvestimento do Empreendedor, com o capital da empresa no patrimônio, a venda com desconto e o bloco na página Profissão
- Adicionada a previdência do Aposentado, com a conversão em renda vitalícia pelo juro real, o resgate com IR regressivo e o bloco na página Profissão
- Adicionados o Pé-de-Meia, a tarifa social e o curso técnico do Auxílio, com a liberação a cada 2 anos, a troca para CLT e o bloco na página Profissão
- Adicionado o relatório da casa do Corretor, com o salário fixo mais a comissão sobre o volume da sala, o placar das recomendações, o selo na Renda variável e o bloco na página Profissão
- Adicionada a escada acadêmica do Recém-formado, com a especialização, o mestrado e o doutorado esticando a carreira, a bolsa isenta, a casa dos pais e o bloco na página Profissão
- Adicionados os imóveis do Locador, com as ofertas pelo IVG-R, o aluguel reajustado pelo IGP-M, a vacância pelo desemprego e pelo PIB, a linha Imóveis na Carteira e o bloco na página Profissão
- Adicionado o Administrador, com a troca de setor, a experiência por setor, o concurso para Servidor e o bloco na página Profissão
- Adicionado o crédito às estratégias e bots, com a alavancagem pelo Ibovespa acima da média de 200 pregões
- Adicionado o console de trapaça do modo debug, com comandos de caixa, ativos, eventos, governo e gestora
- Adicionado o diálogo de compra da preferência e enxugado o card da emissão
- Reorganizada a linha de classificação do ativo
- Adicionado o autocompletar de terminal ao console do modo debug
- Calibradas as profissões contra o poupador da sala e descrita a mecânica de cada uma

### Correções

- Corrigido o diagrama do banco que sumiu da docs com o erd-editor 5
- Corrigidas as telas da gestora e a liquidez diária do caixa dela
- Contada a renda fixa de liquidez diária no caixa que paga a saída da fusão
- Corrigidos o lobby, o aporte no Fundo Soberano, as dicas e o fim da aquisição hostil
- Corrigido o carregamento da partida com gestora incorporada
- Corrigido o botão da boleta preso com o jogo andando e o Máx passado a ser contado no envio
- Corrigida a página do ativo para receber pelos avisos a prévia, os indicadores, os padrões e a estatal já calculados
- Corrigidos os avisos diários do websocket para carregarem o dado das telas
- Corrigidos os avisos das prévias da gestora, da estratégia e do crédito para carregarem o dado
- Corrigidos os avisos do governo para carregarem os painéis prontos
- Corrigidos os avisos do governo em toda página para um resumo leve, e os proventos e as prévias do crédito para acompanharem o dia
- Corrigido o juro do empréstimo comum, que voltava arredondado e com outro saldo ao recarregar a partida
- Corrigido o espaço que faltava no aviso de k alto do impacto de preço
- Corrigido o pregão sem fechamento que entrava na importação e travava o motor
- Corrigidos o lobby, a carteira, as cotas, o console e o perfil do motor apontados no playtest

### Desempenho

- Limitada a série ajustada ao dia da partida e aliviada a página da gestora
- Acelerado o carregamento da partida e montada a carteira só para quem a assina

## 4.2.0 Expansão Gestoras (20/11/2026)

Cada jogador pode fundar a própria gestora, abrir capital numa oferta pública e disputar as cotas na sala. A gestora tem tela própria em abas, carteira separada com o automático, co-gestores, emissão de novas cotas, recompra, rendimentos mensais e uma assembleia de cotistas que troca o gestor ou aumenta a taxa. Duas gestoras podem se fundir, e o tipo de partida novo, a aquisição hostil, começa com todos dentro da própria gestora e dá a vitória ao último de pé, também no modo Equipes. O governo entra no mercado: funda estatais, segura o preço e os dividendos, privatiza e investe pelo Fundo Soberano. A preparação ganha profissões novas, com as vantagens e desvantagens à vista e as rendas das mais desequilibradas ajustadas, e a meta da partida passa a ficar acima do capital inicial de todos na sala. O livro de ofertas do detalhe do ativo foi redesenhado, a topbar ganhou a velocidade em tracinhos e atalhos de teclado, e dá para pôr vários bots de uma vez.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Voltado o desenho dos slots dos jogadores do lobby, em coluna única e sem o badge de bot
- Adicionada a variante de etiqueta com borda ao badge e usado o badge de profissão em Minha preparação
- Locador com aluguel de 1,1× o salário
- Cards de profissão com vantagens e desvantagens
- Removido o teto da contribuição mensal da campanha
- Adicionado vários bots de uma vez
- Separada a carteira do jogador em tabela própria
- Adicionadas as profissões novas
- Redesenhado o livro de ofertas do detalhe do ativo
- Adicionados os models e a migração das gestoras
- Adicionados o formador de mercado, o preço de ranking e as taxas das gestoras
- Integradas as gestoras ao pregão da partida
- Adicionadas as rotas das gestoras e a conta ativa nas rotas de mercado
- Adicionados o fechamento da oferta em 5 pregões, o congelamento da gestora do presidente e as contas do jogador
- Adicionadas a Minha gestora no perfil, a escolha na preparação e a fundação no 1º dia
- Adicionadas a topbar com velocidade em tracinhos e atalhos de teclado e a troca de conta no caixa
- Adicionados os dados da página da gestora e a oferta pública gravada
- Adicionados a aba Gestora da preparação e o cartão das Gestoras nas expansões
- Encolhida a trilha da meta para 150 px abaixo de 1536 px de largura
- Adicionadas as telas da gestora, a troca de conta no mercado e o dono da ordem no livro
- Travado o negócio entre contas do mesmo dono no livro de ofertas
- Adicionadas emissão de novas cotas e recompra nas gestoras
- Adicionada a troca de gestor pela assembleia
- Adicionados os rendimentos mensais das gestoras
- Adicionadas as profissões das expansões
- Adicionados os co-gestores das gestoras
- Adicionada a opção do modo aquisição hostil no lobby
- Adicionados patrimônio na gestora no 1º dia e carência da assembleia no modo aquisição hostil
- Adicionada a oferta automática do modo aquisição hostil no fim da carência
- Adicionada a eliminação de quem perde a assembleia da própria gestora e o fim da partida pela última gestora
- Adicionadas as estatais: fundar, comandar o preço e os dividendos e privatizar
- Adicionado o Fundo Soberano: aporte, compra e venda pelo caixa da topbar e retorno ao Tesouro
- Adicionada a cota de gestora à renda variável, com teto de preço e estratégia de cotas para os bots
- Adicionadas as receitas de estado do canvas para a cota da gestora, a lista de gestoras e a estatal
- Adicionada a taxa a pagar da gestora para o caixa não ficar negativo
- Corrigido o salto de preço de cotas e estatais fundadas e adicionado o aviso de k alto no lobby
- Adicionados o preço vivo e o lucro à vista das estatais
- Adicionada a emissão dirigida e o empréstimo em nome da gestora
- Adicionada a tela da gestora em abas
- Adicionada a assembleia de cotistas com aba própria e aumento de taxa
- Adicionado o automático na carteira da gestora
- Adicionada a página de ofertas públicas
- Adicionada a cor da expansão na conta que opera
- Adicionada a co-gestão combinada no lobby
- Adicionada a aquisição hostil como tipo de partida
- Adicionada a fusão de gestoras
- Adicionada a aquisição hostil no modo Equipes
- Adicionada a meta mínima acima do capital inicial de todos na sala
- Ajustados os números das profissões mais desequilibradas

### Correções

- Trocada a renovação a cada 10 s das páginas da gestora pelo tempo real
- Ajustados a topbar e a faixa da gestora ao desenho aprovado
- Corrigido o nome numerado dos bots em lote e adicionadas as abas Em lote e Individual ao diálogo de bots
- Corrigida a profissão que não voltava ao lobby depois da partida e adicionados o capital do Herdeiro e os selos nos cards de profissão
- Corrigido o resultado da partida que mostrava o ranking de meio de jogo até a busca do fechamento voltar
- Movida a escolha do partido do Comissionado para dentro do cartão da profissão
- Corrigidas as cotas no Levar da carteira, o botão e o total da oferta pública, o menu do Fundo Soberano e os filtros da renda variável, e adicionados o selo de estatal e o nome Mercado
- Corrigida a ordem de data da linha do tempo do 2º turno e dos marcadores de aliança
- Adicionado o valor prometido ao selo e ao diálogo de mudar imposto e gasto
- Removido o selo fixo Novo da aba Estatais
- Corrigida a pendência de caixa que quebrava com cheque especial sem parcela a vencer
- Corrigida a gestora do gestor que vira presidente e liberada mais de uma gestora por jogador

## 4.1.0 Câmbio e Poder (13/11/2026)

O dólar entra na partida: os ativos de fora passam a ser cotados em real e protegem a carteira quando o câmbio sobe, e o caixa em dólar rende o juro americano. A economia ganha o Focus, e a bolsa reage quando o Copom surpreende; o Banco Central autônomo decide em reunião, em passos de 0,25. O governo fecha a conta com impostos e cortes, lança programas com nome e perde aprovação quando governa mal, e a presidência e a base passam a valer a pena, com salário, legado, obras e emendas. A vitória política ganha medida própria, o capital político; qualquer jogador pode abrir um pedido de impeachment; a corrida eleitoral passa a ter três partidos do computador, e o mapa da eleição percorre o tempo. O viver de renda sente a economia e ganha a profissão de cada jogador e imprevistos mais variados. A Central de dados, o lobby, o Mapa, Governo e Eleição, a Renda fixa e os seletores foram redesenhados, e a paleta dos partidos chega a 20 cores, com salas de 12 jogadores.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionados atalhos de valor na compra e na venda do Tesouro
- Adicionados Enter, foco e motivo do botão desabilitado nas telas de valor
- Adicionada a abertura da campanha como notícia fixa em janela central
- Adicionado freio da inflação e crédito encarecido ao crescimento do PIB
- Adicionados impostos e cortes que fecham a conta do governo
- Adicionado nome aos programas de governo
- Permitido SELIC abaixo de zero em futuro com deflação
- Adicionado viver de renda que sente a economia
- Adicionado imprevistos configuráveis e tipos novos no viver de renda
- Adicionado dólar da partida e ativos internacionais
- Adicionado o Focus da partida e a reação da bolsa à surpresa do Copom
- Adicionada a conta em dólar com o juro americano
- Adicionada a profissão no viver de renda
- Adicionado o mapa da eleição ao longo do tempo
- Aberta a orientação da bancada até o fim do dia da votação, com a federação e o acordo explicados
- Aberto o pedido de impeachment por jogador, com o custo explicado antes de confirmar
- Acabados o mapa, o Tesouro, os cards da economia, o selo de partido no jornal e o Fed Funds na prévia
- Adicionados o salário e o legado do presidente
- Adicionadas a obra e a emenda com endereço
- Adicionada a verba de campanha equivalente ao apoio do acordo e documentados os ganhos da presidência e da base
- Adicionado o capital político como medida da vitória política
- Adicionado o botão de convidar vice e convites acumulados
- Adicionada a decisão em reunião ao Banco Central autônomo e ao futuro gerado
- Adicionados tipos de notícia raros em destaque, movimento forte relativo ao ativo e manchetes variadas
- Adicionada a paleta de 16 cores dos partidos e o seletor de cor único
- Ampliada a paleta dos partidos para 20 cores e a sala para 12 jogadores
- Trocado o dourado por um âmbar mais claro e renomeado o âmbar escuro para caramelo
- Adicionados imprevistos variados e a frequência por família
- Adicionados disputa com três partidos do computador, fundo público e caixa único do partido na campanha
- Adicionado o controle R$ | % nos atalhos dos campos de valor
- Redesenhada a Central de dados com abas de indicadores e de ativos
- Redesenhados os seletores e combobox com busca, nome da empresa nas ações e grupo de indisponíveis
- Redesenhado o topo do lobby e movida a profissão para a Minha preparação
- Integrados à tabela da Renda fixa o CDB de liquidez diária e a conta em dólar
- Reunidas as ações do jogador numa aba Suas ações em Governo e Eleição, com a faixa O país
- Reorganizada a tela do Mapa com a lista de estados em faixa larga e as lentes alinhadas

### Correções

- Adicionado aviso de fechamento zerado no gerador do futuro
- Removido o aviso de indicadores técnicos do gráfico de ação
- Removidas as tabelas do Mapa e da Economia e o mini mapa do card da aprovação
- Limitado a 20 caracteres o nome do jogador, do bot, da partida e do backtest
- Convertido para real o preço dos ativos cotados em dólar
- Corrigido o layout da tabela da Central de dados
- Removidas as descrições em excesso do card da conta em dólar
- Ajustado o card da conta em dólar, o aviso do Tesouro e o degradê do card info
- Corrigido o texto dos gráficos para no mínimo 12 px
- Adicionada a punição que segue crescendo no governo ruim e o piso que não conta para o governo do computador
- Corrigido o piso da bolsa e o provento na escala do preço da partida
- Corrigida a nota de desempenho com patrimônio quase zero
- Corrigido o espaço faltante nas classes do Card

## 4.0.0 Dividendos (08/11/2026)

As ações passam a andar com o preço de verdade: a partida usa o preço bruto do pregão, aplica os desdobramentos na quantidade e paga os dividendos no caixa na data ex, inclusive no futuro gerado. Os proventos aparecem na carteira, com o rendimento de cada posição, no detalhe do ativo e nas estatísticas da partida. O Jornal ganha o botão de voltar para hoje e destaca no arquivo o mês em leitura, e a Central de dados arruma a listagem das séries. A linha de migrations recomeça na 4.0: um banco da 3.x não atualiza, e as partidas salvas antes dela não abrem.

**Atenção, esta versão quebra a compatibilidade:** algo que funcionava deixa de funcionar para quem atualiza.

### Quebras

- Recomeçada a linha de migrations na 4.0
- Adicionados o preço bruto, os desdobramentos e os dividendos na partida


### Novidades

- Adicionados os proventos na carteira, no detalhe do ativo e nas estatísticas
- Adicionados o voltar para hoje e o mês em leitura no arquivo do Jornal

### Correções

- Corrigida a listagem de séries da Central de dados

## 3.5.0 Federações e Estados (07/11/2026)

A política ganha geografia: um mapa do Brasil por região e por estado mostra quem lidera, a aprovação do presidente e onde vive cada grupo de eleitores, e a pesquisa sai também por estado. Partidos podem se unir em federações para escapar da barreira e somar votos no Congresso, pagando com o candidato próprio e a rejeição do parceiro. O acordo de base passa a valer até o fim do mandato, e as bancadas cobram mais quando o governo fica fraco.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionado o acordo de base até o fim do mandato
- Adicionado o mapa do Brasil por região e por estado
- Adicionadas as federações partidárias

## 3.4.0 Juros e Tesouro (07/11/2026)

O governo ganha a SELIC nas mãos, e o Tesouro ganha tela própria, com marcação a mercado e resgate automático da renda fixa para cobrir despesas. A economia fica interligada: PIB, desemprego, juros e bolsa passam a se influenciar na partida, e o gerador de futuro troca o choque de inflação por nível e surtos.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionada a evolução do patrimônio por tipo de renda variável
- Adicionadas as séries de PIB e desemprego na Central de dados
- Adicionada a economia interligada
- Adicionadas as parcelas da economia interligada no painel da Economia
- Adicionada a SELIC nas mãos do governo
- Adicionados a tela do Tesouro, a marcação a mercado e o resgate automático de renda fixa
- Adicionado o ícone próprio do Tesouro e a convenção de ícones personalizados
- Trocado o choque de inflação por nível e surtos no gerador de futuro
- Adicionados o PIB e o desemprego à prévia do futuro gerado
- Adicionada à Central a legenda do PIB e do desemprego calculados na partida
- Adicionado o primário que estabiliza a dívida no painel da Economia
- Adicionada a SELIC do presidente livre até 3 pontos por reunião
- Garantida a SELIC da história dentro da janela da reunião do presidente

### Correções

- Separadas as cores dos jogadores das cores dos gráficos
- Calculado o juro do mês sobre a dívida anterior
- Apontado o profile_match para o banco de teste
- Alargado o log das ordens do bot e quebradas as colunas de texto
- Mantido o item Pendências na barra lateral mesmo sem pendências
- Reduzido o selo de pausa a Pausado, com o motivo na dica
- Adicionados avatar e marca nos selects de candidato, vice e rival
- Adicionado o radar do perfil na aba Partido da preparação
- Feito o jornal rolar a página inteira com o arquivo fixo na lateral
- Dimensionadas as compras das estratégias pelo preço de venda do book
- Feito o governo do computador eleito propor com a fila vazia
- Mostrada a mensagem de erro do servidor nos logs do bot e da estratégia
- Removidas as explicações internas do card de novo empréstimo
- Removidas as explicações internas do card do partido
- Removidas as explicações internas das telas de eleição e orientação do partido
- Removida a explicação interna da tela de governo antes da posse
- Atualizado o yfinance para eliminar o aviso do pandas no terminal
- Revertida a atualização do yfinance e filtrado o aviso do pandas no terminal
- Descontada a inflação da bolsa no alvo do crescimento do PIB
- Ajustada a bolsa do futuro gerado para reagir ao juro real e acompanhar a inflação do nível
- Atualizada a leitura dos surtos com o ano de pregões do futuro gerado
- Medida a credibilidade do Banco Central contra o juro real da história
- Corrigido o desemprego da partida que volta devagar ao normal da época

## 3.3.0 Preparação no lobby (04/11/2026)

Cada jogador agora se prepara antes de a partida começar: no lobby, um dialog com abas guarda no perfil o Meu partido, a contribuição ao partido e os parâmetros das estratégias, e o desafio da vela sai da partida para virar uma atividade do lobby, com o placar de cada um. Fundar, filiar-se e sair do partido ficam liberados desde o 1º dia, e a paleta de jogadores e partidos troca para 13 cores que se distinguem também para daltônicos, com o partido já marcado na cor de quem o funda. A Eleição ganha a corrida entre partidos redesenhada e a campanha reorganizada; o Congresso mostra o placar da votação; as contas do governo, o jornal, a carteira, a comparação de partidas e o crédito (com o custo inteiro do empréstimo antes de assinar e o aviso de parcela em atraso) são redesenhados. Partidas longas ficam mais rápidas no fechamento do dia e nas Estatísticas, o modo debug ganha perfil de rota e do motor e o painel de desempenho mede cada etapa do dia, e as tabelas passam a caber na tela com texto de no mínimo 12 px. Os resumos do mês saem, e fica a retrospectiva do ano.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionado o desafio da vela no lobby, em janela de atividade, e removido o da partida
- Adicionada a preparação de cada jogador no lobby, com o Meu partido salvo no perfil
- Adicionados avatar e nome de cada jogador ao seletor do vice
- Adicionado o filtro Na carteira independente da classe na renda variável
- Removida a ordenação pelos cabeçalhos da matriz de correlação
- Removidos os selos a sala vê e marcado com ícone o que só o partido vê
- Removido do diálogo de nova medida o bloco Quem tem esses ativos
- Removidas das telas as curvas do prêmio de risco pela dívida e da escala do investimento
- Reordenados os cartões das configurações, com o tutorial ao lado da posição do jornal e a zona de perigo por último
- Movido o log das ordens do bot para um drawer lateral
- Passado o período do backtest para o seletor de período da sala
- Mostrado o aviso de atualização das Estatísticas também com a partida pausada
- Adicionado um log por boot do servidor, com os anteriores numerados
- Adicionada a contagem acumulada dos eventos do Socket.IO ao painel de desempenho
- Adicionada a medida por etapa do dia ao painel de desempenho
- Adicionados o perfil de rota e o perfil do motor ao modo debug
- Adicionados o py-spy e o script de rodadas do motor
- Trocado o cProfile pelo yappi, com perfil só da rota ou só do motor
- Mantidas as 3 requisições mais lentas de cada rota no perfil das rotas
- Carregadas sozinhas as próximas páginas dos logs ao rolar
- Adicionado o aviso de parcela em atraso no topo do crédito e atualizado o valor do atraso a cada dia
- Mostrada a consequência inteira das pendências com o Pagar em destaque
- Ajustada a tabela da Central de dados para caber no cartão sem rolagem lateral
- Ajustado o formulário do período do backtest para caber na coluna
- Ajustadas as tabelas para caber na tela e o texto para no mínimo 12 px
- Reorganizada a aba da campanha da eleição
- Redesenhada a corrida entre partidos da Eleição
- Adicionado placar e acesso à casa eleita na votação do Congresso
- Ajustado o jornal ao desenho aprovado com histórico paginado por mês
- Adicionada a fonte IBM Plex Serif nas manchetes do jornal
- Adicionado o bloco com o custo inteiro do empréstimo antes de assinar
- Ajustada a carteira com a base dos percentuais, alturas iguais e meta fora da escala
- Ajustada a comparação de partidas com os eixos em grade e o ranking sem barra de retorno
- Redesenhadas as contas do governo em uma coluna, com impostos e receita juntos
- Liberados fundar, filiar-se e sair do partido desde o 1º dia da partida
- Adicionada a contribuição do partido salva no perfil, com pendência do mês não pago
- Adicionados os parâmetros das estratégias salvos no perfil
- Redesenhada a preparação do lobby num dialog com abas
- Trocada a paleta de jogadores e partidos por 13 cores que se distinguem também para daltônicos

### Correções

- Corrigida a chapa do fundador que concorre sem vice na preparação do lobby
- Corrigida a leitura dos eventos do segundo turno, que quebrava o resumo do mês, as estatísticas e as conquistas
- Limitado o crescimento do PIB e reduzido o peso da bolsa nele, que derrubava partidas longas
- Corrigida a alavancagem sem patrimônio, que aparecia como traço no crédito
- Corrigido o tooltip das séries da Economia, que mostrava a data no lugar do nome
- Adicionado o estado de erro na tela de resultado, que ficava no esqueleto
- Corrigido o ranking velho das Estatísticas, que não era refeito ao voltar à tela
- Arredondados os pontos da nota de risco, que saíam do cartão do crédito
- Corrigida a mensagem de erro das páginas de Governo, Eleição, Economia e Crédito, que dizia que a conexão caiu
- Corrigido o jornal, que ficava no esqueleto quando as preferências falhavam
- Corrigido o diálogo de promessas, que misturava a falha da prévia com a regra e deixava anunciar
- Corrigida a janela de notícias, que dizia que o tempo corria com a partida pausada
- Corrigido o plural dos pontos indecisos no aviso de apoio do 2º turno
- Corrigido o plural da projeção das promessas quando a chapa só tem uma
- Corrigido o cartão de promessas do Governo, que deixava colunas vazias com uma ou duas promessas
- Corrigido o plural de compras e vendas na aba de operações quando há só uma
- Corrigido o texto do prêmio de risco, que escrevia ponto(s) em vez de concordar com o valor
- Corrigido o cabeçalho do desafio da vela, que escrevia o número da pergunta no fim da frase
- Corrigidos os nomes cortados do lobby, que ficavam sem dica e sem espaço ao lado do seletor de cor
- Corrigida a estratégia do bot nas tabelas de estatísticas, que ficava cortada sem dica
- Corrigidos os cartões de partido da eleição, que cortavam o nome sem dica
- Corrigida a faixa do dia da renda variável, que colava mínimo e máximo em preços longos
- Corrigido o relatório final, que dizia o que faltava para a meta e para o 1º depois de a partida acabar
- Corrigidos os cartões de pesquisa e eleitorado, que anunciavam uma primeira pesquisa depois de a campanha acabar
- Corrigido o diálogo da votação, que abria com uma dica aberta e a tabela rolada
- Corrigida a janela do desafio da vela, que passava de 768 px de altura e escondia os botões de voto
- Corrigida a cor dos partidos do computador, que ficavam cinza na Eleição e coloridos no Congresso
- Corrigida a Eleição entre os turnos, que mostrava a pesquisa do 1º turno já apurado ao lado da do 2º
- Corrigida a tabela de transferência do 2º turno, que chamava de exatos votos que são estimativa
- Corrigido o arredondamento da transferência do 2º turno, que fazia as partes de uma linha não somarem o total
- Corrigido o diálogo do resultado do turno, que só abria ao vivo e não voltava após recarregar a página
- Corrigida a data da posse, que mostrava o primeiro pregão do ano em vez de 1º de janeiro
- Corrigida a prévia de promessas, que seguia com números da lista anterior e deixava anunciar enquanto recalculava
- Corrigida a nota de crédito, que ignorava parcela vencida e sem pagar depois de 12 meses
- Corrigido o painel final do desafio da vela, que comemorava mesmo com 0 acertos
- Corrigido o cartão do desafio da vela, que sumia enquanto carregava e quando falhava
- Corrigida a coluna Quando das ordens abertas, que mostrava a hora real em vez do dia da partida
- Centralizados na vertical os selos da barra lateral
- Alinhados à linha os algarismos do jornal
- Igualado o tamanho dos botões da estratégia
- Aberta pelo teclado e pelo toque a dica dos padrões de vela
- Limitada à altura da tela a janela de nova medida e esticado o seletor de mudança
- Posta em coluna própria a ação dos alertas
- Mantida à vista a proposta anterior ao trocar de bancada na negociação
- Limpo o cache de consultas ao sair e ao encerrar a conta
- Mostrado o nome da série no tooltip do gráfico do backtest
- Desenhada a linha do Ibovespa que chega depois no backtest
- Contida na borda a tabela do cartão de risco da nota
- Trocado por seletor de ano o campo até quando do gerador de futuro
- Explicado na dica do rótulo o retorno sobre o aportado dos rankings
- Migrados para o lugar da ação do alerta os botões encaixados à mão
- Ajustados os tipos das estratégias ao pandas 3.1
- Adicionados o voto de cada jogador, a posição no cabeçalho e o nome do padrão no desafio da vela
- Adicionado o nome do padrão sob as velas também na pergunta do desafio da vela

### Desempenho

- Calculado uma vez só o fator de impacto de cada dia no histórico dos bots
- Gravado o snapshot do dia só com o balanço, sem montar a carteira da tela
- Removidos os resumos do mês e mantida só a retrospectiva do ano
- Montada a janela de preços dos bots em arrays, sem passar pelo pandas
- Limitado o fechamento do crédito aos snapshots da janela da nota
- Gravados os snapshots do dia numa consulta só para todos os jogadores
- Descontada a duração do dia na espera entre os pregões
- Calculado o volume médio do impacto numa consulta por ativo
- Calculado o histórico da nota numa passada só pela partida
- Lido o histórico das Estatísticas só com as colunas usadas
- Planejada cada consulta do banco com os valores dela

## 3.2.0 Orçamento e Congresso (29/10/2026)

O governo passa a ter contas: a receita vem das alíquotas, o gasto e os juros pesam no resultado, a dívida cresce com o déficit e o prêmio de risco encarece os títulos novos do Tesouro. As medidas de gasto público mexem na inflação, na SELIC e na bolsa, e o painel da economia ganha PIB, desemprego e dívida. O Congresso é eleito por cadeiras, cada bancada segue a orientação do líder do partido, o impeachment é votado e o governo negocia apoio por emendas clicando no hemiciclo. A campanha e o segundo turno ganham avisos, toasts e resultado por grupo; o jornal ganha manchetes do Congresso e dos acordos; o partido do computador que assume sem vice passa a propor medidas; e os cartões de Governo, Eleição e Economia mostram esqueleto e erro próprios.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionados o orçamento do governo, a dívida pública, o prêmio de risco do Tesouro e o PIB e o desemprego no painel da economia
- Adicionadas as medidas de gasto público com o efeito na inflação, na SELIC e na bolsa
- Adicionados o Congresso eleito por cadeiras, as bancadas orientadas pelo líder e o impeachment votado
- Adicionados os acordos de apoio por emenda com as bancadas, negociados pelo hemiciclo
- Adicionado o governo do partido do computador que assume sem vice e propõe medidas pelos eleitores dele
- Adicionadas as manchetes da posse do Congresso, do acordo fechado, da medida de gasto, da virada e da volta atrás, a janela do jornal limitada a uma por pregão e o aviso de caixa negativo só como pendência
- Adicionados os avisos de apoio e da véspera, os toasts dos resultados, o cabeçalho e o cartão do 1º turno e o resultado do 2º turno com barra, selo, virada e grupos
- Adicionados o passo do rival desabilitado, o alcance da TV, a linha dos extremos do comício, o alerta de repetição com quem fez a 1ª, o cartão de quem não é filiado e o botão Ver nos toasts da campanha
- Adicionados os pontos de aviso de Governo e Eleição no menu, a explicação de quando cada pendência some, o aviso do acordo na aba Congresso e o botão Ver nos toasts dos acordos
- Adicionado o cartão com esqueleto e erro próprios, aplicado à base, às contas, às ações de campanha e à proposta de acordo

## 3.1.0 Eleição disputada (29/10/2026)

A eleição agora é uma disputa de verdade: o eleitorado se divide em grupos, cada um com a sua opinião sobre os partidos, e a campanha tem ações (TV, evento, comício e ataque) decididas com o dado. As promessas de campanha são cobradas no fim do mandato, o segundo turno tem disputa com virada possível, e a aprovação do governo passa a depender da satisfação de cada grupo. O painel da economia mostra a SELIC, o IPCA e a meta de inflação, e o jornal da partida traz manchetes de economia, empresas e marcos históricos, com as pendências ao lado do menu. Também entram a evolução do patrimônio redesenhada, a compra de cripto em fração para estratégias e bots, o filtro Na carteira na renda fixa e o selo de partida pausada.

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Ajustado o layout da aba Expansões, da sigla do partido e da rentabilidade por jogador
- Desligar o automático direto no aviso das boletas travadas
- Adicionado o filtro Na carteira à renda fixa
- Adicionado o aviso de abertura da campanha com lembretes das chapas e da véspera do 1º turno
- Acelerada a abertura das estatísticas em partida longa
- Convite de vice para qualquer jogador da sala
- Host remove jogador da sala no lobby
- Adicionado o botão para abrir a pasta de configurações e a de logs
- Adicionadas oito conquistas sobre IR, setores, impacto de preço, Especialista, equipes, mercado gerado e nota geral
- Ajustados os acabamentos das telas de estatísticas, lobby, correlação, ajustes e indicadores
- Adicionada a caixa de entrada com o resumo do mês e a retrospectiva do ano
- Removidos código e dependências sem uso e adicionados o Knip e o deptry à checagem
- Ligado o plugin de acessibilidade do oxlint e corrigidos os achados
- Ligado o modo strict do pyright em config, routes e main.py
- Marcados como obrigatórios os campos com valor padrão nas respostas da API
- Ligado o noUncheckedIndexedAccess no frontend e tratados os itens ausentes
- Ligado o exactOptionalPropertyTypes no frontend e tratadas as props opcionais
- Ligada a regra no-unnecessary-condition no oxlint e removidas as condições desnecessárias
- Adicionado o selo de partida pausada com o motivo e o destaque da velocidade máxima na barra da partida
- Adicionada a contagem de imprevistos ao fim da partida de viver de renda
- Adicionada a compra e venda fracionária de cripto às estratégias e aos bots
- Redesenhados a evolução do patrimônio e a distribuição na carteira
- Adicionados os grupos de eleitores com bandeiras, apoio, rejeição e pesquisa com margem de erro
- Adicionado o painel da economia com a SELIC, o IPCA, o juro real, a meta de inflação e as mudanças do Copom
- Adicionada a aprovação do governo pela satisfação de cada grupo de eleitores, com alvo, carência e contagem do impeachment
- Adicionadas as ações de campanha com o dado: TV, evento, comício e ataque, com histórico e verba de base
- Adicionadas as promessas de campanha cobradas no fim do mandato, com rendimento por grupo e balanço
- Adicionado o segundo turno com disputa por grupo de eleitores, declaração de apoio, contribuição e pesquisa semanal
- Adicionado o jornal da partida com manchetes por tipo, página de histórico, resumos em Estatísticas e avisos configuráveis
- Adicionadas as pendências da partida com lista ao lado do menu, aviso ao nascer e ação que resolve cada uma
- Adicionado o noticiário da partida com manchetes de economia, empresas e marcos históricos e o filtro de ativos da carteira

### Correções

- Removida a notificação de saída dos bots ao iniciar a partida
- Alavancagem sem limite quando o patrimônio não é positivo
- Nome do presidente eleito no aviso da posse e no resultado
- Corrigido o layout estreito do destaque da renda fixa, do cabeçalho da eleição e do cartão das pastas do app
- Reiniciado o formulário de empréstimo depois de assinar o contrato
- Ocultado o 0% de pesquisa no convite de vice antes da primeira pesquisa

## 3.0.0 Governo & Política (25/10/2026)

- A expansão Governo & Política: os jogadores fundam partidos, disputam eleições em dois turnos, governam por mandatos de quatro anos, propõem medidas de imposto ao Congresso e acompanham a aprovação do governo.
- As dicas de análise técnica no gráfico: padrões de vela reconhecidos, legendas dos indicadores e o desafio da vela.
- A janela Como jogar, com os tópicos de compra, tipos de ordem e alavancagem.
- O guia para escrever um bot pela API, com um bot de exemplo.
- As conquistas passam a ser guardadas mesmo quando a partida em que saíram é excluída.

As partidas salvas da 2.3 abrem direto; da 2.0 à 2.2, abra uma vez na 2.3 antes.

**Atenção, esta versão quebra a compatibilidade:** algo que funcionava deixa de funcionar para quem atualiza.

### Quebras

- Exigida a 2.3 para atualizar as partidas salvas da 2.0, 2.1 e 2.2


### Novidades

- Adicionada a eleição por partidos na expansão Governo & Política
- Adicionados os detalhes que faltavam na eleição da expansão Governo & Política
- Adicionado o governo com impostos, Congresso e aprovação
- Adicionado o guia do bot pela API com bot de exemplo
- Adicionada a janela Como jogar com os tópicos de compra, tipos de ordem e alavancagem
- Adicionadas as dicas de análise técnica com padrões de vela, legendas dos indicadores e o desafio da vela

### Correções

- Corrigido o tópico de Alavancagem para a métrica do app e movido o núcleo do tutorial para shared
- Corrigidas as datas lidas do índice do pandas para o pyright não depender da inferência
- Corrigidos o Voltar ao lobby duplicado e o botão Remover na configuração do backtest
- Mantidas as conquistas quando a partida em que saíram é excluída

## 2.3.0 (24/10/2026)

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionada ordenação em todas as tabelas de dados
- Adicionada a exclusão de ativos na Central de dados
- Adicionado o crédito com nota de risco, empréstimos e parcelas
- Atalhos de valor da renda fixa somando ao campo
- Adicionado o modo automático com estratégias por jogador
- Adicionado o aviso de quando as estatísticas atualizam
- Adicionada a renda fixa com liquidez diária e resgate em qualquer pregão
- Adicionadas as estratégias prontas de comprar e segurar, rebalanceamento, IFR, rompimento e momentum
- Adicionados os bots na sala
- Adicionado o gráfico da nota ao longo da partida
- Adicionado o gráfico de ações que acompanha o preço
- Adicionada a lembrança da última configuração da partida
- Adicionada a classe cripto com quantidade fracionária
- Adicionado o seletor de período da partida com linha do tempo
- Adicionados os presets de partida
- Adicionados os indicadores técnicos
- Voltado o quadrado da marca no cabeçalho da sala
- Adicionado o link de ajuda para quando os amigos não entram na sala
- Adicionada a compra a mercado por valor e ajustada ao caixa
- Adicionado o total gasto no retorno da ordem
- Adicionada a compra a mercado por valor e o botão Tudo na boleta
- Adicionado o modo backtest para testar estratégias sem esperar o jogo
- Adicionada a correção de erros de dado do yfinance na importação e na Central de dados

### Correções

- Corrigidas a pausa e a sincronização das operações de investimento
- Canceladas as ordens abertas ao parar ou terminar a partida
- Corrigido o gráfico das estratégias para acompanhar o dia da partida
- Corrigidos ícones e textos do crédito para bater com o desenho
- Corrigida a contagem de ordens abertas ao ligar o automático
- Corrigido o encerramento do loop com pregão travado ou erro no meio da partida
- Movida a chave de correção de erros de dado para o painel de importação

## 2.2.0 (22/10/2026)

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionada a gravação automática de demonstrações com zoom automático
- Adicionado o proxy do Vite na porta do config.toml
- Adicionado o botão de excluir partida salva no lobby
- Permitido importar ações diferentes com o mesmo nome
- Guardado o ticker da B3 sem o .SA e acrescentado só ao consultar o yfinance
- Adicionadas as conquistas com catálogo declarativo, tela, aviso e entradas
- Unificada a conversão entre as regras da partida e o formulário do lobby
- Adicionados os testes das contas feitas no frontend, com o Vitest
- Adicionados os testes da conexão em tempo real, do loop e da carga da partida
- Adicionado o Modo Especialista, que esconde as ajudas da renda fixa
- Adicionadas as screenshots que faltavam na demonstração e o download das imagens no build dos docs
- Adicionado o logo do simulador
- Adicionada a atividade de cada jogador na sala
- Trocada a marca do app pelo logo do simulador
- Otimizadas as consultas de cotações e a reutilização do catálogo na partida

### Correções

- Regenerado o openapi na versão 2.1.0
- Corrigido o teste de configurações para usar o banco descartável
- Corrigida a barra do topo das conquistas fora da partida para seguir o design

## 2.1.0 (21/10/2026)

Suas partidas salvas e o `config.toml` continuam valendo.


### Novidades

- Adicionado o modo debug
- Adicionado o painel de desempenho
- Adicionado o fallback de polling ao Socket.IO
- Adicionado o modo em equipes ao backend e ao lobby
- Adicionado o modo em equipes às estatísticas
- Adicionado o modo em equipes ao fechamento da partida
- Completado o modo em equipes com esqueleto, placar vazio, legenda e coluna na média
- Completado o modo em equipes com legenda única, leitura do risco e nomes longos
- Registradas as requisições HTTP nos arquivos de log no modo debug
- Adicionado o modo corrida à meta
- Adicionado o modo viver de renda
- Adicionado o gerador de séries sintéticas
- Adicionados o encaixe de nível e o choque de inflação ao gerador de séries
- Adicionada a geração de dados futuros na Central de dados

### Correções

- Corrigidos os avisos e o título do painel de desempenho
- Ajustados textos do modo em equipes conforme o design
- Ajustado o convite do lobby para ocupar uma vaga e a linha toda no modo em equipes
- Alinhado o nome das equipes nas regras da partida ao design
- Adicionados os ícones do modo de jogo nas regras da partida
- Corrigidas as regras do lobby que voltavam com o nome da partida anterior
- Corrigida a saída do jogador da sala ao fechar uma de duas abas abertas

## 2.0.0 (17/10/2026)

**Acesso antecipado.** A primeira versão desde a 1.0.0, de fevereiro de 2026. Muita coisa mudou, em resumo:

- **Visual novo** em todas as telas, com um design system próprio.
- **Várias partidas salvas**, comparação entre elas e fechamento de partida com pódio e vencedor.
- **Multiplayer mais completo**: cor por jogador, entrada no meio da partida e status online e offline.
- **Estatísticas por abas**, com nota geral decomposta em eixos e métricas de risco.
- **Renda fixa com indicadores reais do Banco Central**, imposto de renda na venda de ações, setores na carteira e ferramenta de correlação entre ativos.
- **Central de dados** para importar ativos fora da partida, com sugestão de código ao digitar.
- **Postgres embarcado** no executável do Windows: não precisa instalar banco.

**Atenção: as partidas salvas da 1.0.0 não abrem nesta versão.** O banco de dados mudou de estrutura e não há migração dos dados antigos. A partir da 2.0.0, as atualizações aplicam as mudanças do banco nas partidas salvas sozinhas.


### Novidades

- Implementado tipagem automática a partir da openapi
- Implementado one start
- Implementado displayMoneyCompact
- Implementado tabela de Status dos Ativos
- Adicionado novas opções no lobby
- Implementado feat de múltiplas simulações/saves
- Melhorado tipagem de eventos WS
- Atualizado visual
- Adicionado modo only nos scripts
- Serializado Decimal como string e unificado cálculo de renda fixa no backend
- Adicionado comparação entre simulações com ranking calculado no backend
- Adicionado impacto de preço das ordens configurável por partida
- Alterado snapshot para diário com renda fixa lida do motor
- Adicionado métricas de risco do desempenho
- Adicionado migrations com Alembic no lugar do create_all
- Adicionado diagrama do banco gerado dos models na documentação
- Adicionado indicadores reais do Banco Central na renda fixa
- Adicionado Central de dados fora da partida
- Adicionado geração do OpenAPI dos docs a partir das rotas
- Alterado tipos do frontend para serem gerados do OpenAPI dos docs
- Adicionado IR na venda de renda variável
- Adicionado setores e segmentos com visão por setor na carteira
- Adicionado estatísticas em abas por dimensão
- Adicionado nota geral decomposta por eixo
- Adicionado fechamento de partida com pódio e critério de vitória
- Adicionado ferramenta de correlação entre ativos
- Adicionados os tokens e as fontes do visual novo
- Adicionadas as variantes do visual novo no design system
- Redesenhados a barra lateral e o topo do app
- Redesenhados o carregamento, a página não encontrada e os avisos
- Redesenhado o login com o aviso de nickname existente no próprio card
- Redesenhado o lobby com regras em painel lateral e simulações salvas com status e vencedor
- Redesenhada a Central de dados com importação, situação e classificação na própria tela
- Redesenhada a carteira com resumo, aportado no gráfico, setores e régua de isenção do IR
- Redesenhada a lista de renda variável como tabela de mercado com faixa do dia e 30 dias
- Redesenhado o detalhe da ação com boleta, prévia da ordem, IR estimado e livro da sala
- Redesenhada a renda fixa com tabela comparável, taxa do dia e boleta com projeção
- Redesenhadas as estatísticas com destaque da colocação, nota por eixo e mapas de calor
- Redesenhado o fim de partida com vencedor, pódio e destaques da sala
- Redesenhada a comparação de simulações com letra e cor por partida, você contra você e eixo desde o início
- Redesenhada a correlação com ativos por setor, meia matriz, par fixado e destaques
- Redesenhadas as configurações e a página de estratégias em desenvolvimento
- Ajustados diálogos, painéis, topo e barra lateral ao design revisado
- Ajustados lobby, regras da partida e simulações salvas ao design revisado
- Usado o tipo do yFinance para definir a classe do ativo importado
- Ajustada a Central de dados ao design revisado
- Incluídos o nome da empresa na posição e a colocação do jogador nas simulações salvas
- Ajustada a carteira ao design revisado com evolução em faixas por classe
- Ajustadas as listas de renda variável e renda fixa ao design revisado
- Ajustados o detalhe da ação, a boleta e o livro de ofertas ao design revisado
- Incluídos os meses fechados no ranking das estatísticas
- Ajustadas as abas das estatísticas ao design revisado
- Ajustado o fim de partida com o relatório e as abas no mesmo cabeçalho
- Mantidos os atalhos da correlação à vista e unificada a escala de cor dos destaques
- Ajustada a comparação de simulações com resumo, ranking e você contra você
- Ajustados o 404, os avisos empilhados e as configurações ao design revisado
- Redesenhada a página de Estratégias com prévias ilustradas
- Separados os logs por assunto, com error.log só dos erros
- Traduzidas para português as mensagens de erro do backend
- Adicionado o diagrama do banco navegável nos docs
- Adicionada a cor exclusiva por jogador na partida com seleção da partida salva
- Adicionado o seletor de cor, a sigla de duas letras e a seleção da partida salva no lobby
- Adicionada a entrada no meio da partida e a lotação da partida salva no lobby
- Travadas as regras da partida salva selecionada
- Adicionada a bolinha de status online e offline dos jogadores
- Adicionada a faixa de nova partida ao diálogo de escolha e o aviso de lotação em Alert
- Adicionados os estados do card de partida salva: carregando, erro, vazio e regras em só leitura
- Trocado o atalho da última salva pelo botão de escolher partida e o selo no diálogo
- Adicionado o Postgres oficial embarcado no executável do Windows
- Adicionados a sugestão de código ao digitar o ativo e o cache do perfil do yfinance

### Correções

- Clean de lazy imports por conta de import circular
- Feito name ser obrigatório
- Corrigido bug ao criar simulações
- Corrigido gráfico do TradingView não funcionando
- Adicionado lock para as operações de posição e saldo
- Pequenas correções
- Corrigido erro 500 na compra de renda fixa sem saldo
- Corrigido trava de migration que recusava remover tabela vazia
- Restringido abertura automática do navegador ao executável
- Ajustados a leitura do par na correlação e a cor do avatar no perfil
- Traduzida para o português a linha técnica dos erros da API
- Corrigidos o recuo dos links, os rótulos do gráfico da carteira e os meses repetidos no eixo
- Ajustados os detalhes de estatísticas, comparação e resumo da carteira após a validação
- Simplificada a mensagem de partida lotada
- Invertida a ordem entre iniciar nova simulação e o atalho da última salva

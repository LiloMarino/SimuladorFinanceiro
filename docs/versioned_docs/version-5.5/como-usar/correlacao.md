# Correlação entre ativos

A tela de **Correlação** mostra o quanto os ativos andam juntos, antes de você montar uma carteira ou uma estratégia. Duas posições "diferentes" podem ser a mesma aposta, e é isso que a tela revela.

![A matriz de correlação entre um ativo de cada setor](/demo/screens/correlation.png)

:::tip[Procurando outra coisa?]
O que é a correlação, como ela é calculada e por que ela importa para diversificar está em [Correlação e diversificação](../como-funciona/correlacao.md).
:::

## Onde abrir

- Durante a partida, pelo menu **Correlação**, no grupo Ferramentas. A janela termina sempre na data da simulação, e um selo no alto mostra "até \{data\} · data da simulação".
- Fora da partida, pelo card **Correlação entre ativos**, na seção "Fora da partida" do lobby. Aqui a janela pode terminar em qualquer dia: o campo **Data final da janela** começa no último pregão importado e não passa dele.

Sem preços importados, a tela mostra um aviso e, fora da partida, o botão **Abrir Central de dados** (veja [Central de dados](./central-de-dados.md)).

## Escolher os ativos

O card **Ativos**, à esquerda, lista as ações agrupadas por setor. Marque de dois a 20 ativos (o contador mostra "N de 20"); o campo **Buscar ticker** filtra a lista. Atalhos:

- **Minha carteira**, na partida, marca as ações que você tem. Só aparece com pelo menos dois ativos em carteira.
- **Um de cada setor** marca um ativo de cada setor, o ponto de partida para ver quais setores andam juntos.
- **Limpar** desmarca tudo.

Com menos de dois ativos marcados, a tela pede que você escolha pelo menos dois.

## Escolher a janela

A janela é o período olhado até a data final: 6 meses, 1 ano (o padrão), 3 anos ou 5 anos. Janelas curtas mostram como os ativos andam agora; janelas longas mostram o comportamento de fundo.

## Ler a matriz

O card **Quanto andam juntos** é a matriz. Cada célula é um par de ativos; como o par A × B é o mesmo que B × A, a matriz mostra só a metade de baixo. O **Ibovespa** fica numa linha à parte, como referência do mercado.

A cor mostra o sentido e a força: vermelho para correlação positiva (andam juntos), azul para negativa (vão em direções opostas). Quanto mais forte a cor, mais longe de zero. A legenda resume a escala: −1 são opostos, 0 são independentes e 1 andam juntos.

Uma célula com um traço (—) significa que o par não tem número: passe o mouse para ver o motivo. Pode ser que os dois tenham poucos pregões em comum ou que um deles tenha ficado parado na janela. Aumentar a janela ou esperar a partida avançar resolve o primeiro caso.

## Fixar um par e ver os destaques

Clique numa célula para fixar o par no painel ao lado: o valor, a faixa de leitura ("andam muito juntos", "quase independentes") e quantos pregões em comum entraram no cálculo. O painel também traz os **Destaques**:

- **Mais parecidos:** o par que mais anda junto.
- **Melhor par pra diversificar:** o par com a menor correlação.
- **Sua carteira:** a correlação média entre as ações que você tem, na partida. Um número alto diz que a carteira tem várias posições que, na prática, são uma aposta só.

![Escolhendo ativos na Correlação, abrindo a matriz e clicando numa célula para fixar o par](/demo/gifs/correlation.gif)

## Ver também

- [Correlação e diversificação](../como-funciona/correlacao.md): a conta e a leitura do número.
- [Carteira](./carteira.md): as posições que você já tem.

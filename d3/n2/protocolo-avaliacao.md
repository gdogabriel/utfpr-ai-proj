# Protocolo de avaliação do projeto — modelo para preencher

<!--
Como usar: copie este arquivo para a raiz do seu repositório como
`protocolo-avaliacao.md` e preencha cada seção RESPONDENDO NOS
COLCHETES — apague os guias `[responda aqui]` conforme responde, e
MANTENHA as perguntas e os títulos: é o que torna o documento audível
por quem não o escreveu. A seção 3 é obrigatória com as três
declarações declaradas nela. No fim do arquivo há UM PROTOCOLO
PREENCHIDO, de outro domínio — é referência de FORMA, não para copiar
números: quando o seu estiver pronto, apague a seção do exemplo.
-->

**Projeto:** [responda aqui] · **Autor:** [responda aqui]

Este documento declara, ANTES de qualquer resultado, como este projeto
será julgado. Ele é normativo: a entrega final da D3, o Contrato de
Entrada da D4 e as decisões de melhoria das disciplinas seguintes
passam por aqui.

## 1. Métrica primária

<!-- Definição operacional exata. As três perguntas: COMO se calcula
(a fórmula ou o procedimento, sem ambiguidade), SOBRE QUAL conjunto,
e O QUE conta como sucesso. "Dar boas respostas" não é métrica. -->

[responda aqui]

## 2. Métricas secundárias

<!-- CUSTO por caso (o que entra na conta: tokens? chamadas de
ferramenta? horas de máquina? — declare a unidade e como se mede),
LATÊNCIA por percentis (p50 e p95 — como medida, sobre quantas
invocações), e UMA métrica de qualidade específica do seu domínio.
A D4 usa exatamente estas definições dela: definição vaga aqui produz
comparação inútil lá. -->

[responda aqui]

## 3. Unidade experimental e não determinismo — SEÇÃO OBRIGATÓRIA

<!-- Este protocolo adota a escolha declarada da disciplina. As três
declarações abaixo FICAM no documento — o que você preenche é a
resposta de cada pergunta, depois de cada declaração. -->

- **A unidade experimental é o caso de teste.** Repetições da mesma
  entrada são combinadas numa métrica por caso antes de qualquer teste.
- **Como as repetições são combinadas** — média ou maioria — e quantas
  execuções por caso, com temperatura e semente declaradas.
- **Pseudorreplicação é falha fatal**: declarar 60 casos × 5 execuções
  como 300 observações infla os graus de liberdade e valida melhorias
  que são ruído.

Perguntas a responder: o que é um caso no SEU projeto, e por que os
casos são independentes entre si (ou onde deixam de ser — casos sobre o
mesmo documento não são independentes)? Quantas execuções por caso, com
qual temperatura e qual semente? Por média ou por maioria, e por quê?

[responda aqui]

## 4. Conjunto de avaliação

<!-- Quantos casos hoje, como foram construídos (de onde vieram as
entradas, quem rotulou, o que conta como rótulo correto), como será
ampliado na D7. QUAL arquivo é o conjunto de espera — o que só se olha
no fim — e como você evita vazamento (nenhum ajuste de variante
olhando o conjunto de teste). -->

[responda aqui]

## 5. Procedimento de comparação

<!-- Qual teste estatístico você usa para comparar duas versões. Pareado
(as duas versões sobre os MESMOS casos — o padrão da disciplina) ou não.
Nível de significância. Como reporta o tamanho de efeito (a diferença em
pontos percentuais) e o intervalo de confiança (por reamostragem, com a
semente). Lembre: com menos de 25 pares discordantes, o teste pareado é
o binomial exato. -->

[responda aqui]

## 6. Tamanho de amostra necessário

<!-- Qual é a melhoria MÍNIMA de interesse do projeto (em pontos
percentuais), e quantos casos ela exige com poder de 80% e significância
de 5% — com o kit da disciplina (`comum/amostra.py`, função
`casos_para_diferenca`), nos dois desenhos. A implicação: o que esta
conta diz sobre as afirmações que o tamanho atual do seu conjunto
sustenta. -->

[responda aqui]

## 7. Critério de decisão

<!-- A FRASE que define quando uma versão nova substitui a anterior. No
formato da frase de conclusão: (1) a diferença observada, com a unidade;
(2) o intervalo, com o nível de confiança; (3) sobre quantos casos, e
como foram obtidos; (4) o que isso permite ou não permite decidir. O
desfecho "o intervalo inclui o zero" tem ação própria no seu critério:
não trocar — e decidir se vale ampliar o conjunto. -->

[responda aqui]

## 8. Riscos de medição conhecidos

<!-- O que pode fazer o SEU número mentir. Os que a disciplina ensinou:
variantes tímidas (diferença real menor que o ruído), vazamento de
conjunto de teste (ajustar olhando o teste invalida a medição),
comparações múltiplas (testar 20 variantes e escolher a melhor fabrica
um vencedor por acaso), pseudorreplicação, latência reportada por média.
Quais valem para o seu projeto, e o que você faz a respeito de cada um. -->

[responda aqui]

---

# Exemplo preenchido — outro domínio, para ver a forma

<!--
Domínio FICTÍCIO (triagem de chamados de suporte de TI), preenchido
por inteiro como referência de forma. Os números estatísticos foram
calculados de verdade com o kit da disciplina (semente 20260901);
NÃO copie os números — o seu projeto tem os seus. Quando o seu
protocolo estiver pronto, apague esta seção.
-->

**Projeto:** Triago — triagem automática de chamados de suporte de TI · **Autor:** (exemplo)

## 1. Métrica primária

Taxa de acerto da classificação de prioridade: proporção de chamados
cujas prioridade atribuída pelo agente é igual à prioridade rotulada
pelo analista sênior, sobre o conjunto de avaliação (item 4). Fórmula:
acertos / casos. Sucesso hoje: acima de 0,75 — a triagem manual do
turno da noite acerta 0,68, medido sobre os mesmos casos.

## 2. Métricas secundárias

- **Custo por caso**: tokens de entrada + saída da chamada ao modelo,
  na tabela de preços publicada do provedor, somados às chamadas de
  ferramenta de busca no histórico do chamado. Unidade: R$ por chamado
  avaliado. Premissa do orçamento: 300 chamados/mês.
- **Latência**: p50 e p95 sobre as invocações do conjunto, medida do
  envio do prompt à resposta pronta. Premissa declarada: sem concorrência
  (uma chamada por vez). A média fica DESPREZADA como métrica de
  qualidade — em distribuição de tempo de resposta, a média mente.
- **Qualidade específica do domínio**: taxa de chamados críticos
  classificados como críticos (o custo de errar para baixo em chamado
  crítico é o incidente que ninguém abriu).

## 3. Unidade experimental e não determinismo

- **A unidade experimental é o caso de teste.** Repetições da mesma
  entrada são combinadas numa métrica por caso antes de qualquer teste.
- **Como as repetições são combinadas** — média ou maioria — e quantas
  execuções por caso, com temperatura e semente declaradas.
- **Pseudorreplicação é falha fatal**: declarar 60 casos × 5 execuções
  como 300 observações infla os graus de liberdade e valida melhorias
  que são ruído.

Um caso é um chamado histórico real, anonimizado. Seis casos derivam do
mesmo incidente (um desligamento que gerou cinco chamados) e não são
independentes entre si — eles são tratados como UM caso composto na
análise, e o conjunto declarado de 60 já desconta a fusão. Cada caso é
avaliado 2 vezes por variante, temperatura 0, semente declarada no
notebook; as duas execuções são combinadas por MAIORIA — com duas
execuções, empate conta como erro do caso, que é a leitura conservadora.

## 4. Conjunto de avaliação

60 casos rotulados (a ampliação feita na AO1, a partir dos 30 da D2):
chamados reais do último trimestre, com a prioridade correta rotulada
pelo analista sênior. Rótulo duvidoso foi descartado, não adivinhado
(7 descartes). O arquivo do conjunto está no repositório
(`dados/chamados-rotulados.csv`); o vetor de acertos das duas variantes,
em `acertos.csv`. Conjunto de espera: 20 chamados de meses anteriores ao
período do conjunto, guardados em `dados/espera.csv` — só se olham DEPOIS
da escolha da variante final, no relatório. Nenhum ajuste de variante
olha o conjunto de teste; a comparação de variantes roda sobre o
conjunto, e o espera existe para confirmar (ou derrubar) a escolha.

## 5. Procedimento de comparação

Comparação pareada: as duas versões sobre os mesmos 60 casos, a diferença
caso a caso. Teste: binomial exato sobre os pares discordantes quando
houver menos de 25, aproximação normal acima disso — o programa do kit
escolhe e diz qual usou. Significância 5%, bilateral. Tamanho de efeito
reportado em pontos percentuais; intervalo de confiança da DIFERENÇA por
reamostragem (10.000 reamostragens, semente 20260901, nível 95%) — e não
a comparação de dois intervalos separados, que não decide nada.

## 6. Tamanho de amostra necessário

Melhoria mínima de interesse: +5 pontos percentuais. Com o kit
(`casos_para_diferenca(0.05, taxa_base=0.75)`, poder 0,80,
significância 0,05, correlação 0,70): **336 casos pareados** — ou 2.188
avaliações no desenho não pareado. Para a diferença que esta
comparação de fato observou (+10 pontos), o mesmo cálculo dá **83 casos
pareados**. Implicação: com 60 casos, o poder para +5 pontos é de
21,5% — um "não sei ainda" sobre uma melhoria de cinco pontos é o
resultado esperado, não uma falha; para decidir diferenças deste
tamanho, o conjunto tem de passar de 300 casos (a ampliação da D7).

## 7. Critério de decisão

A versão nova substitui a atual quando a diferença pareada é favorável e
o intervalo de 95% NÃO inclui o zero — com o custo por caso da versão
nova não maior que 10% do da atual. Frase de conclusão no formato
exigido: *"a variante B acertou 6 casos a mais que a A (+10,00 pontos
percentuais), com IC 95% de [−3,33; +23,33] por reamostragem, sobre 60
casos pareados; com esta amostra a diferença não se distingue do acaso —
não troco de versão, e a ampliação do conjunto para 300+ casos fica
planejada para a D7."*

## 8. Riscos de medição conhecidos

- **Variantes tímidas**: a diferença real entre regras por palavra-chave
  e poucos-exemplos pode ser menor que o que 60 casos enxergam — a
  resposta honesta é "não sei ainda", e o critério do item 7 já trata
  isso como desfecho, não como falha.
- **Vazamento**: os 20 casos de espera só são abertos no fim; nenhum
  prompt foi ajustado olhando-os.
- **Comparações múltiplas**: testei 3 variantes, não 20; se a busca de
  variantes crescer, a correção de Bonferroni entra no procedimento do
  item 5 antes de mais testes.
- **Pseudorreplicação**: o número de observações de qualquer teste é o
  número de CASOS (60), nunca 60 × execuções.
- **Latência por média**: reportada por p50/p95; a média só aparece para
  mostrar por que não é usada.
- **Rotulador único**: um único rotulador é um risco de viés; os rótulos
  duvidosos foram descartados, e a D7 prevê segunda rotulagem numa
  amostra para medir a discórdia.

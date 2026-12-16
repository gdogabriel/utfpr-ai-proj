# Folha de observação — Laboratório 03

**As quatro perguntas do slide 42, cada uma com a saída da consulta que a
sustenta.** Respondidas por escrito, fazem parte da entrega.

**1. Os cinco mais próximos fazem sentido para um humano?**

Leia as cinco frases que voltaram. Para cada uma: ( ) faz  ( ) não faz
O trecho que você esperava ver e não veio: ______________

| Caminho | Distância | Trecho | Faz sentido? | Justificativa |
|---|---|---|---|---|
| `brutos/os-003.txt` | `0.000` | O carro do cliente não pega de manhã, só depois que esquenta. Já trocou bateria e continua. | (x) faz  ( ) não faz | É a própria referência. É sobre motor. |
| `brutos/os-038.txt` | `0.349` | Marcha lenta oscilando e carro morrendo no semáforo. Corpo de borboleta com sujeira acumulada. | (x) faz  ( ) não faz | Falha de marcha lenta. É sobre motor. |
| `brutos/os-025.txt` | `0.382` | Amortecedores dianteiros com óleo vazando. Substituição em par recomendada para manter a estabilidade. | ( ) faz  (x) não faz | Vazamento em amortecedor. É sobre suspensão. |
| `brutos/os-048.txt` | `0.399` | Rodas dianteiras arrastam em manobra fechada. Achado: medidas de pneu fora da especificação da tabela. | ( ) faz  (x) não faz | Pneu fora do padrão. É sobre rodas. |
| `brutos/os-010.txt` | `0.400` | Suspensão traseira batendo em lombada com barulho oco. Verificar batentes e coxins das molas. | ( ) faz  (x) não faz | Barulho em lombada. É sobre suspensão. |

O trecho que você esperava ver e não veio:

| Caminho | Distância | Trecho | Justificativa |
|---|---|---|---|
| `brutos/os-004.txt` | `0.648` | Dificuldade de partida a frio; motor exige várias tentativas pela manhã antes de entrar em funcionamento. | Queixa parecida com `os-003` (partida a frio). Ficou fora do top 5. |

**2. Algum resultado óbvio ficou de fora? Por quê?**

Dica garantida: os registros 3 e 4 do pacote dizem a MESMA coisa com palavras
diferentes — um informal, um técnico. O 4 apareceu entre os vizinhos do 3?
Se não apareceu, por que você acha que o vetor os separou?

> Não apareceu entre os `5` primeiros.
> O registro `3` (`os-003`) usa linguagem informal ("não pega de manhã"), enquanto o registro `4` (`os-004`) usa termos técnicos ("dificuldade de partida a frio").
> Quase todas as palavras mudam entre os dois textos ("carro", "bateria", "esquenta" contra "motor", "funcionamento", "tentativas"), o que afastou os vetores (`0.648`).

**3. O que muda na ordem quando você troca a medida de distância?**

Rode a consulta com `<->` (euclidiana) no lugar de `<=>` (cosseno) e compare
a ordem. Mudou muito? Por que a normalização dos vetores do pacote importa
aqui? (a resposta está no comentário do `gerar-vetores.py`)

> A ordem não mudou: `os-003` (`0.0000`), `os-038` (`0.8359`), `os-025` (`0.8739`), `os-048` (`0.8938`) e `os-010` (`0.8940`).
> Mudaram apenas os valores numéricos das distâncias.
> A distância de cosseno (`<=>`) compara apenas o ângulo e tolera vetores fora da norma `1.0`.
> Já a distância euclidiana (`<->`) depende do comprimento do vetor: sem `normalizar()` para norma `1.0` em `d4/lab3/gerar-vetores.py`, a ordem mudaria; com todos na norma `1.0`, o ranking fica idêntico ao do cosseno.

**4. Quanto tempo a consulta leva com e sem índice?**

(Sem ideia de como medir? `EXPLAIN ANALYZE` na frente da consulta.)

> Sem índice: `0.066` ms · Com índice: `0.247` ms

O número decepcionou? É o que o slide anterior afirmou que ia acontecer
nesta escala — e o enunciado avisou.

> Sim, o índice não reduziu o tempo nesta escala de `50` linhas.
> O planejador do PostgreSQL escolheu `Seq Scan` mesmo com o índice HNSW criado, pois ler `50` registros em sequência custa menos que percorrer o índice.

---

**E, se você usou uma das camadas de apoio**, ou a rota gravada da pasta
`gravado/`, registre aqui qual — sem penalidade nenhuma:

> Usei o esqueleto (`d4/lab3/esqueleto/01-criar-a-tabela.sql` e `02-indexar-e-buscar.sql`) com os vetores do pacote (`d4/lab3/vetores/`) no PostgreSQL em container (`pgvector/pgvector:0.8.6-pg16`).

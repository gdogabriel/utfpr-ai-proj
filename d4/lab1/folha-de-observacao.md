# Folha de observação — Laboratório 01

**As quatro perguntas do slide 33, cada uma com o número que a sustenta.**
Respondidas por escrito, fazem parte da entrega.

**1. Quanto tempo levou a primeira construção? E a segunda?**

> Primeira: `16.1` s
> 
> Segunda: `0.1` s

A diferença entre as duas é um conceito, não sorte. Qual?

> Cache de camadas (*layer cache*). O Docker reutiliza as camadas sem alteração da construção anterior (`CACHED`), em vez de executar cada instrução de novo.

**2. Qual o tamanho final da imagem, em megabytes?**

(`docker images lab01`)

> `299` MB

**3. O que aconteceu quando você alterou uma linha do código?**

Altere uma linha em `src/`, construa de novo e anote o tempo:

> `0.3` s.

O que NÃO foi refeito nessa construção?

> O Docker reaproveitou em cache (`CACHED`) a cópia de `requirements-app.txt` (`[construcao 3/4]`), a instalação das dependências (`pip install` em `[construcao 4/4]`) e a cópia de `/instalado` (`[stage-1 3/4]`).
>
> O Docker executou apenas `COPY src/ ./src/` (`0.1 s`).

**4. E quando alterou o arquivo de dependências?**

Acrescente uma linha em `requirements.txt` (pode ser `rich`), construa de novo e anote o tempo:

> `16.1` s.

O que essa construção refez que a anterior não refez?

> A alteração em `requirements-app.txt` invalidou o cache a partir de `[construcao 3/4]`. O Docker refez a cópia das dependências (`0.0 s`), o `pip install` (`12.6 s`), a cópia de `/instalado` (`[stage-1 3/4]`, `1.4 s`) e `COPY src/ ./src/` (`[stage-1 4/4]`, `0.0 s`).

---

**E, se você usou uma das camadas de apoio** (o esqueleto ou a solução), ou a
rota gravada da pasta `gravado/`, registre aqui qual — sem penalidade nenhuma;
é informação para o professor, não nota:

> Não aplicável. Usei o esqueleto (`d4/lab1/esqueleto/`) com o projeto padrão (AMS) da raiz do repositório, o arquivo `requirements-app.txt` enxuto para as dependências do app e o [src/ams/exemplo.py](../../src/ams/exemplo.py) adaptado às chaves do dataset AI4I 2020 esperadas por [src/ams/baseline.py](../../src/ams/baseline.py).

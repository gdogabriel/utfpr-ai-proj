# Folha de observação — Laboratório 02

**As quatro perguntas do slide 16, cada uma com a saída de comando que a
sustenta.** Respondidas por escrito, fazem parte da entrega.

**1. O banco responde pelo nome do serviço, ou só pelo endereço local?**

O que você usou na `BANCO_URL` dentro do container: `postgresql://postgres:${POSTGRES_PASSWORD}@banco:5432/projeto`

<!-- (Cuidado com a armadilha da nota do professor: testar de FORA do container
usa outra rota de acesso.) -->

> $ `docker compose -f infra/docker-compose.completo.yml run --rm app python -c "import os, urllib.parse; u = urllib.parse.urlparse(os.environ['BANCO_URL']); print(u.hostname, u.port, u.path)"`
>
> `banco 5432 /projeto`
>
> O container `app` acessa o banco pelo nome do serviço (`banco`) na rede interna do Compose.
> O acesso não usa `localhost`.

**2. Quantos segundos entre o container subir e aceitar conexão?**

`0.9` s no PostgreSQL e `5.7` s até o `Healthy` do Compose. <!-- (compare o horário do `Started` do banco com a primeira conexão aceita; os registros do banco mostram quando ele ficou pronto) -->

> O container `banco` iniciou (`Started`) em `14:33:44.326 UTC`.
> O PostgreSQL aceitou conexões (`[1] ready to accept connections`) em `14:33:45.228 UTC`, após `0.9 s`.
> Como o `healthcheck` usa `interval: 5s`, o Docker confirmou `Healthy` (`exit=0`) em `14:33:49.492 UTC` (`5.7 s` no Compose) e iniciou `app` em `5.8 s`.
>
> ```text
> $ docker compose -f infra/docker-compose.completo.yml up -d
>  ✔ Network ams-completo_default    Created   0.0s
>  ✔ Volume ams-completo_dados_banco Created   0.0s
>  ✔ Container ams-completo-banco-1  Healthy   5.7s
>  ✔ Container ams-completo-app-1    Started   5.8s
>
> $ docker inspect -f 'Created: {{.Created}}{{println}}Started: {{.State.StartedAt}}{{println}}{{range .State.Health.Log}}Health:  {{.Start}} -> {{.End}} (exit={{.ExitCode}}){{println}}{{end}}' ams-completo-banco-1
> Created: 2026-12-05T14:33:44.211047384Z
> Started: 2026-12-05T14:33:44.326388926Z
> Health:  2026-12-05 14:33:49.397956261 +0000 UTC -> 2026-12-05 14:33:49.49242147 +0000 UTC (exit=0)
>
> $ docker compose -f infra/docker-compose.completo.yml logs banco | grep 'ready to accept'
> banco-1  | 2026-12-05 14:33:45.228 UTC [1] LOG:  database system is ready to accept connections
> ```

**3. Derrube e suba de novo: o dado continua lá?**

(x) sim  ( ) não — a saída que prova: `resultado: visita numero 5 registrada no banco`

> O comando `down` preservou o volume nomeado `dados_banco`.
> Após `up -d`, o contador continuou a crescer e chegou a `5`.

**4. Agora derrube apagando volumes (`down -v`). E agora?**

( ) continua  (x) sumiu — a saída que prova: `resultado: visita numero 2 registrada no banco`

> O comando `down -v` excluiu o volume `dados_banco`.
> Na nova subida, o banco recriou a tabela `visitas` do zero.
> O serviço `app` registrou a visita `1` no `up -d`, e o comando `run --rm app` registrou a visita `2`.

---

**E, se você usou uma das camadas de apoio**, ou a rota gravada da pasta
`gravado/`, registre aqui qual — sem penalidade nenhuma:

> Não aplicável. Usei o esqueleto (`d4/lab2/esqueleto/docker-compose.completo.yml` e `d4/lab2/esqueleto/.env.example`) com o projeto padrão (AMS).
> Incluí `src/ams/demo_banco.py` e adicionei `psycopg[binary]` em `requirements-app.txt`.

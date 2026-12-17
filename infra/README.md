# Infraestrutura do AMS — Assistente de Manutenção Segura (D4 · AO1)

Este guia descreve como subir, configurar e verificar o stack completo do **Assistente de Manutenção Segura (AMS)** com um único comando.

**Caminho seguido:** Caminho padrão (perfil completo com containers locais) adaptado ao pacote `src/ams/`.

---

## 1. Variáveis de ambiente (`infra/.env`)

1. Copie o modelo de variáveis para `infra/.env`:
   ```bash
   cp infra/.env.example infra/.env
   ```
2. Preencha as variáveis obrigatórias do perfil completo (use apenas letras e números em senhas):

| Variável | O que preencher (perfil completo) |
|---|---|
| `POSTGRES_PASSWORD` | Senha alfanumérica do banco PostgreSQL |
| `OBJETOS_ACCESS_KEY` | Usuário do servidor MinIO local |
| `OBJETOS_SECRET_KEY` | Senha do servidor MinIO local (mínimo 8 caracteres) |
| `OBJETOS_BUCKET` | `projeto` (padrão) |
| `MODELO_ORIGEM` | `local` |
| `MODELO_URL` | `http://modelo:11434/v1` |
| `MODELO_NOME` | `qwen2.5:3b-instruct-q4_K_M` |
| `RASTROS_DESTINO` | `local` |
| `RASTROS_URL` | `http://rastros:6006` |
| `N8N_ENCRYPTION_KEY` | Cadeia alfanumérica longa para cifrar credenciais no n8n |
| `API_PORT` | `8000` (padrão) |

Deixe `BANCO_URL`, `OBJETOS_URL`, `AUTOMACAO_URL` e `GEMINI_API_KEY` vazias no perfil completo: o arquivo `infra/docker-compose.yml` monta esses endereços pelos nomes de serviço internos.

---

## 2. Comandos de subida e verificação

1. Subir todos os 6 serviços com um único comando:
   ```bash
   docker compose -f infra/docker-compose.yml up --wait --build
   ```
2. Executar o verificador de dentro da rede do stack:
   ```bash
   docker compose -f infra/docker-compose.yml exec api python scripts/verifica_stack.py
   ```
3. Conferir as rotas da API do AMS:
   ```bash
   curl -s http://localhost:8000/health
   curl -s http://localhost:8000/saude
   ```
4. Baixar o modelo local no container `modelo` (opcional para subida; necessário para inferência local):
   ```bash
   docker compose -f infra/docker-compose.yml exec modelo ollama pull qwen2.5:3b-instruct-q4_K_M
   docker compose -f infra/docker-compose.yml exec modelo ollama list
   ```
5. Derrubar o stack preservando volumes (`down`) ou removendo volumes (`down -v`):
   ```bash
   docker compose -f infra/docker-compose.yml down
   ```

---

## 3. Busca por similaridade demonstrada no domínio AMS (Item 5)

Com o stack de pé, baixe o modelo de embeddings local (`all-minilm`, `384` dimensões) no serviço `modelo` e execute o script de carga e busca de dentro do container `api` (sem precisar instalar `.venv` na máquina local):

```bash
docker compose -f infra/docker-compose.yml exec modelo ollama pull all-minilm
docker compose -f infra/docker-compose.yml exec api python scripts/busca_vetorial_ams.py
```

### Procedência dos vetores do AMS

| Atributo | Valor |
|---|---|
| **Origem** | `50` ordens de serviço de manutenção preditiva do domínio AMS (`scripts/ams_trechos.csv`, modos TWF/HDF/PWF/OSF/RNF e normas NR-10/NR-12/NR-35) |
| **Quantidade** | `50` trechos (`2025-10-02` a `2026-08-25`) |
| **Modelo de vetor** | `all-minilm` via Ollama local (`http://modelo:11434/api/embed`) |
| **Dimensão** | `384` |
| **Normalização** | Sim (norma `1.0` aplicada em `scripts/busca_vetorial_ams.py`) |
| **Quando** | `2026-12` |

### Resultado observado no `ams-stack` (`documentos_carregados: 50`)

- **Sem filtro de data (top 5 de `ams/os-003.txt`):**
  1. `ams/os-003.txt` (`2025-10-14`, `dist=0.0000`) — referência ("ferramenta da prensa esta cega e quase quebrando... parada preventiva").
  2. `ams/os-046.txt` (`2026-08-10`, `dist=0.3265`) — desgaste de ferramenta em `191 min` na zona de fronteira.
  3. `ams/os-016.txt` (`2026-01-11`, `dist=0.4070`) — prensa tipo `L` com `218 min` de desgaste acumulado e bloqueio LOTO.
  4. `ams/os-030.txt` (`2026-04-20`, `dist=0.4646`) — ruídos no corte com ferramenta acima de `208 min` (`TWF`).
  5. `ams/os-045.txt` (`2026-08-03`, `dist=0.4680`) — teste do botão de emergência na linha de prensas (`NR-12`).
- **Com filtro `criado_em >= '2026-01-01'`:** saiu `ams/os-003.txt` (`2025-10-14`) e entrou `ams/os-026.txt` (`2026-03-23`, `dist=0.4695`, desgaste em `194 min` na zona de fronteira).

---

## 4. Explicação da arquitetura (Caminho padrão)

### Papel de cada serviço no AMS

| Serviço | Imagem / Origem | Papel no AMS | Volume nomeado |
|---|---|---|---|
| `banco` | `pgvector/pgvector:0.8.6-pg16` | Armazena registros de manutenção, ordens de serviço e vetores `vector(384)` na tabela `documentos` (com `maintenance_work_mem=256MB`). | `dados_banco` |
| `objetos` | `bitnamilegacy/minio:2025.7.23-debian-12-r3` | Armazenamento compatível com S3 para o bucket `projeto` com os 5 prefixos (`brutos`, `processados`, `indices`, `modelos`, `avaliacao`). | `objetos_dados` |
| `modelo` | `ollama/ollama:0.33.2` | Serve o modelo de linguagem local (`qwen2.5:3b-instruct-q4_K_M`) via API OpenAI-compatível na rede interna (`http://modelo:11434/v1`). | `dados_modelo` |
| `automacao` | `n8nio/n8n:2.37.7` | Orquestra fluxos de automação de alertas e relatórios de manutenção sem depender do banco do projeto. | `dados_n8n` |
| `rastros` | `arizephoenix/phoenix:version-20.5.0` | Coleta rastros de telemetria (OTLP) das chamadas do AMS localmente para preservar dados industriais sensíveis. | `dados_rastros` |
| `api` | `build: ..` (`Dockerfile` do AMS) | Expõe `ams.api:app` (`/saude`, `/health`, `/avaliar`, `/docs`), prepara `vector`/`documentos`/bucket na subida e aplica as regras do AMS. | — |

### O que cada `healthcheck` garante (e o que não garante)

| Serviço | Comando do `healthcheck` | O que garante | O que **não** garante |
|---|---|---|---|
| `banco` | `pg_isready -U postgres -d projeto` | O PostgreSQL aceita conexões na base `projeto`. | Não garante que a extensão `vector` esteja ativa nem que a tabela `documentos` tenha as colunas corretas (isso é validado em `scripts/verifica_stack.py`). |
| `objetos` | `curl -fsS http://localhost:9000/minio/health/live` | O processo HTTP do MinIO responde na porta `9000`. | Não garante que as credenciais `OBJETOS_ACCESS_KEY`/`OBJETOS_SECRET_KEY` sejam válidas nem que o bucket `projeto` e os 5 prefixos existam (um `.env` vazio dá `healthy` e depois `403`). |
| `modelo` | `ollama list` | O daemon do Ollama responde localmente. | Não garante que o modelo `qwen2.5:3b-instruct-q4_K_M` já tenha sido baixado (pode responder com lista vazia). |
| `automacao` | `wget -q -O- http://localhost:5678/healthz` | O servidor HTTP do n8n está ativo. | Não garante que os fluxos estejam importados ou ativos. |
| `rastros` | `urllib.request.urlopen('http://localhost:6006/')` | A interface HTTP do Phoenix responde na porta `6006`. | Não garante que a aplicação já tenha enviado rastros OTLP válidos. |
| `api` | `urllib.request.urlopen('http://localhost:8000/health')` | O `uvicorn` iniciou, rodou o `lifespan` de subida e responde HTTP `200` em `/health`. | Como `/health` sempre retorna HTTP `200` com `pronto: false` quando há dependência caída, o `urlopen` sozinho não lê o campo `pronto`; quem verifica `pronto` e cada sonda é `scripts/verifica_stack.py`. |

### Observações reais de execução (por serviço)

- **`banco`:** Na subida inicial do `ams-stack`, atingiu `Healthy` em `11.6 s` (`SELECT 1 ok` em `banco:5432/projeto`, extensão `vector` ativa e tabela `public.documentos` criada pela subida da API). No Lab 02, usar `@` na `POSTGRES_PASSWORD` quebrou a URL de conexão e exigiu `down -v` porque o PostgreSQL grava a senha na primeira criação do volume.
- **`objetos`:** Atingiu `Healthy` em `11.6 s` e criou o bucket `projeto/` com os 5 prefixos (`brutos`, `processados`, `indices`, `modelos`, `avaliacao`). Ao parar o serviço (`docker compose -f infra/docker-compose.yml stop objetos`), `scripts/verifica_stack.py` acusou `Could not connect to the endpoint URL: "http://objetos:9000/projeto"` no item `[4]`, `/health` retornou `"pronto": false` com `"objetos": "falhou"`, e o item `[8]` do verificador resumiu `pronto=false; caídas: objetos`.
- **`modelo`:** Atingiu `Healthy` em `11.6 s`. Antes do `ollama pull`, o verificador reportou aviso neutro (`➖ serviço no ar, NENHUM modelo baixado — ausente, não falha`) sem derrubar o stack; após `ollama pull qwen2.5:3b-instruct-q4_K_M`, o modelo (`1.9 GB`, ID `357c53fb659c`) passou a aparecer em `ollama list`.
- **`automacao`:** Atingiu `Healthy` em `11.6 s` e respondeu em `http://automacao:5678/healthz`.
- **`rastros`:** Atingiu `Healthy` em `21.6 s` (o mais lento na primeira subida) e respondeu em `http://rastros:6006` (coletor local Phoenix).
- **`api`:** A primeira construção da imagem `ams-stack-api` levou `51.6 s` (`pip install` em `38.2 s`) e subiu `Healthy` em `16.4 s`; após ajustar um `import` restante em `scripts/verifica_stack.py` (`ModuleNotFoundError: No module named 'api'` na linha 400), o rebuild com cache levou `0.6 s` e a API subiu `Healthy` em `6.8 s`, respondendo `/health` (`"pronto":true`) e `/saude` (`"status":"ok","modo":"online"`).

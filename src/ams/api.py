"""API local do AMS — FastAPI com verificação honesta de dependências (D1 + D4).

Rotas:
    GET  /saude    estado rápido da API e modo (offline/online) — contrato da D1.
    GET  /health   verifica cada dependência do stack e reporta uma a uma — D4 AO1.
    POST /avaliar  recebe uma ordem de serviço e devolve parecer validado — D1.

Rodar:
    uvicorn ams.api:app --reload
"""

from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException

from ams.config import carregar_config
from ams.llm import ErroLlm, avaliar_risco
from ams.modelos import AvaliacaoRisco, OrdemServico


def _ambiente(nome: str, padrao: str = "") -> str:
    valor = os.environ.get(nome, "")
    return valor.strip() or padrao


# ── regras de rota e sondas compartilhadas com scripts/verifica_stack.py ─────


def rota_automacao() -> str:
    return _ambiente("AUTOMACAO_URL", "http://automacao:5678")


def automacao_configurada() -> bool:
    return bool(os.environ.get("AUTOMACAO_URL", "").strip())


def rota_rastros() -> str:
    destino = _ambiente("RASTROS_DESTINO")
    if destino == "hospedado":
        return "hospedada"
    return "local" if destino == "local" else "nenhuma"


def _sonda_banco() -> None:
    import psycopg

    with psycopg.connect(os.environ["BANCO_URL"], connect_timeout=3) as conexao:
        conexao.execute("SELECT 1")


def _sonda_objetos() -> None:
    from ams import objetos

    objetos.cliente().head_bucket(Bucket=objetos.bucket())


def _sonda_automacao() -> None:
    if not automacao_configurada():
        return
    resposta = httpx.get(f"{rota_automacao()}/healthz", timeout=3.0)
    resposta.raise_for_status()


def _sonda_rastros() -> None:
    rota = rota_rastros()
    if rota == "hospedada":
        return
    if rota == "nenhuma":
        raise RuntimeError(
            "nenhuma rota de rastros configurada — RASTROS_DESTINO está "
            "vazia; use 'local' ou 'hospedado'"
        )
    resposta = httpx.get(_ambiente("RASTROS_URL"), timeout=3.0)
    resposta.raise_for_status()


DEPENDENCIAS = {
    "banco": _sonda_banco,
    "objetos": _sonda_objetos,
    "automacao": _sonda_automacao,
    "rastros": _sonda_rastros,
}


def _preparar_banco() -> None:
    """Cria a extensão vector e a tabela documentos de forma idempotente."""
    import psycopg

    with psycopg.connect(os.environ["BANCO_URL"], autocommit=True) as conexao:
        conexao.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS documentos (
                id        bigserial PRIMARY KEY,
                caminho   text NOT NULL,
                trecho    text NOT NULL,
                criado_em timestamptz DEFAULT now(),
                vetor     vector(384)
            )
            """
        )


def _preparar_objetos() -> None:
    from ams import objetos

    objetos.garantir_estrutura()


PREPARACOES = (
    ("banco", lambda: _preparar_banco()),
    ("objetos", lambda: _preparar_objetos()),
)

PREPARACAO_FALHOU: dict[str, str] = {}


@asynccontextmanager
async def _vida(_app: FastAPI):
    """Prepara banco e bucket na subida sem derrubar o processo em caso de falha."""
    PREPARACAO_FALHOU.clear()
    for nome, preparar in PREPARACOES:
        try:
            preparar()
        except Exception as erro:  # noqa: BLE001
            PREPARACAO_FALHOU[nome] = type(erro).__name__
            print(
                f"preparação de {nome} não rodou — {type(erro).__name__}: {erro}",
                file=sys.stderr,
            )
    yield


app = FastAPI(
    title="AMS — Assistente de Manutenção Segura",
    description="Avalia risco de falha e normas aplicáveis de uma ordem de serviço (D1/D4).",
    version="0.2.0",
    lifespan=_vida,
)

CONFIG = carregar_config()


@app.get("/saude")
def saude() -> dict[str, str]:
    """Endpoint de verificação rápida: a API está de pé e em que modo está."""
    return {"status": "ok", "modo": "offline" if CONFIG.modo_offline else "online"}


@app.get("/health")
def health() -> dict[str, object]:
    """Verifica cada dependência do stack e reporta qual falhou."""
    estado: dict[str, str] = {"api": "ok"}
    for nome, sonda in DEPENDENCIAS.items():
        try:
            sonda()
            estado[nome] = "ok"
        except Exception:  # noqa: BLE001
            estado[nome] = "falhou"
    if not automacao_configurada():
        estado["automacao"] = "não configurada — fluxo em Python"
    if rota_rastros() == "hospedada":
        estado["rastros"] = "rota hospedada, não conferida aqui"
    for nome, tipo in PREPARACAO_FALHOU.items():
        if estado.get(nome) == "ok":
            estado[nome] = f"falhou na preparação da subida ({tipo})"
    pronto = not any(str(v).startswith("falhou") for v in estado.values())
    return {"pronto": pronto, "detalhe": estado}


@app.post("/avaliar", response_model=AvaliacaoRisco)
def avaliar(ordem: OrdemServico) -> AvaliacaoRisco:
    """Recebe uma ordem de serviço e devolve o parecer validado.

    Falhas da camada de modelo (cota, esquema, rede) viram 503: o problema
    é do fornecedor, não do cliente que chamou — e a resposta diz o que
    fazer, no mesmo padrão do resto do curso.
    """
    try:
        return avaliar_risco(ordem, CONFIG)
    except ErroLlm as erro:
        raise HTTPException(
            status_code=503,
            detail=f"camada de modelo indisponível: {erro}",
        ) from erro

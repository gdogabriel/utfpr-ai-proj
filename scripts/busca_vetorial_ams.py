# -*- coding: utf-8 -*-
"""Gera embeddings do domínio AMS via Ollama (`all-minilm`), carrega no pgvector
e demonstra a busca por similaridade (Item 5 da AO1 — D4).

Execução (de dentro do stack `ams-stack`, sem precisar de `.venv` no host):
    docker compose -f infra/docker-compose.yml exec modelo ollama pull all-minilm
    docker compose -f infra/docker-compose.yml exec api python scripts/busca_vetorial_ams.py
"""

from __future__ import annotations

import csv
import math
import os
import sys
from pathlib import Path

import httpx
import psycopg

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_TRECHOS = RAIZ / "scripts" / "ams_trechos.csv"
REFERENCIA = "ams/os-003.txt"


def normalizar(vetor: list[float]) -> list[float]:
    norma = math.sqrt(sum(x * x for x in vetor))
    if norma == 0:
        raise RuntimeError("embedding retornado com norma zero")
    return [x / norma for x in vetor]


def gerar_embedding(texto: str, url: str, modelo: str) -> list[float]:
    resposta = httpx.post(
        url,
        json={"model": modelo, "input": texto},
        timeout=30.0,
    )
    resposta.raise_for_status()
    vetor = resposta.json()["embeddings"][0]
    return normalizar(vetor)


def main() -> int:
    banco_url = os.environ.get("BANCO_URL", "").strip()
    if not banco_url:
        print("❌ BANCO_URL vazia. Execute de dentro do container `api` do stack.", file=sys.stderr)
        return 2

    embed_url = os.environ.get("EMBEDDING_URL", "http://modelo:11434/api/embed").strip()
    embed_model = os.environ.get("EMBEDDING_MODEL", "all-minilm").strip()

    with ARQUIVO_TRECHOS.open(encoding="utf-8", newline="") as arquivo:
        trechos = list(csv.DictReader(arquivo))

    print(f"Carregando {len(trechos)} trechos do AMS de {ARQUIVO_TRECHOS.name}...")
    print(f"Modelo de embeddings: {embed_model} ({embed_url})")

    registros: list[tuple[str, str, str, str]] = []
    for linha in trechos:
        vetor = gerar_embedding(linha["trecho"], embed_url, embed_model)
        vetor_sql = "[" + ",".join(f"{x:.6f}" for x in vetor) + "]"
        registros.append((linha["caminho"], linha["trecho"], linha["criado_em"], vetor_sql))

    with psycopg.connect(banco_url, autocommit=True) as conexao:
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
        conexao.execute("TRUNCATE TABLE documentos RESTART IDENTITY")
        with conexao.cursor() as cur:
            cur.executemany(
                "INSERT INTO documentos (caminho, trecho, criado_em, vetor) "
                "VALUES (%s, %s, %s::timestamptz, %s::vector)",
                registros,
            )
        total = conexao.execute("SELECT count(*) FROM documentos").fetchone()[0]
        print(f"✅ documentos_carregados: {total}")

        conexao.execute(
            "CREATE INDEX IF NOT EXISTS documentos_vetor_hnsw "
            "ON documentos USING hnsw (vetor vector_cosine_ops)"
        )
        print("✅ índice HNSW criado/garantido após a carga (vector_cosine_ops)")

        print(f"\n=== Top 5 mais próximos de {REFERENCIA} (sem filtro de data) ===")
        linhas = conexao.execute(
            """
            SELECT caminho, criado_em::date, trecho,
                   vetor <=> (SELECT vetor FROM documentos WHERE caminho = %s) AS distancia
            FROM documentos
            ORDER BY distancia
            LIMIT 5
            """,
            (REFERENCIA,),
        ).fetchall()
        for caminho, data, trecho, dist in linhas:
            print(f"  {caminho:14s} | {data} | dist={dist:.4f} | {trecho}")

        print(f"\n=== Top 5 mais próximos de {REFERENCIA} (criado_em >= 2026-01-01) ===")
        linhas_2026 = conexao.execute(
            """
            SELECT caminho, criado_em::date, trecho,
                   vetor <=> (SELECT vetor FROM documentos WHERE caminho = %s) AS distancia
            FROM documentos
            WHERE criado_em >= '2026-01-01'
            ORDER BY distancia
            LIMIT 5
            """,
            (REFERENCIA,),
        ).fetchall()
        for caminho, data, trecho, dist in linhas_2026:
            print(f"  {caminho:14s} | {data} | dist={dist:.4f} | {trecho}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

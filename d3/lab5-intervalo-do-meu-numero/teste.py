"""Testes do Laboratório 05 — a prova de que o intervalo é o do kit, com semente.

Como usar (da pasta do laboratório, depois de preencher as anotações):
    python teste.py                             # confere anotacoes-intervalo.md
    python teste.py outro-arquivo.md            # ou confere outro arquivo
    python -m pytest teste.py -q                # a mesma conferência pelo pytest

Duas famílias:

  1. AS TAREFAS — a chamada ao kit devolve o intervalo esperado para a
     demonstração (semente fixa, resultado reprodutível), a metade é a
     primeira metade das linhas e a razão é largura/largura;
  2. AS ANOTAÇÕES — o critério do slide 20 e as quatro perguntas do
     slide 21: semente registrada (o programa faz), larguras anotadas (o
     programa faz) e as quatro respostas escritas (você faz).

Se os testes falham citando `...` (Ellipsis), as TAREFAS ainda estão em
branco — esse é o estado de partida.
"""

from __future__ import annotations

import importlib.util
import math
import re
import sys
from pathlib import Path

import numpy as np

_AQUI = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("esqueleto", _AQUI / "esqueleto.py")
esqueleto = importlib.util.module_from_spec(_spec)
sys.modules["esqueleto"] = esqueleto
_spec.loader.exec_module(esqueleto)  # type: ignore[union-attr]

# O gabarito da demonstração: kit do B01, semente 20260901 — reproduzível.
DEMO_A = np.asarray(esqueleto.carregar_demo()[1][0])


def test_o_intervalo_da_variante_usa_o_kit_com_a_semente():
    calculo = esqueleto.intervalo_da_variante(DEMO_A)
    assert calculo is not None, "a TAREFA 1 ainda está em branco"
    assert calculo.semente == esqueleto.SEMENTE, (
        "a semente não foi a fixa do laboratório — o professor não consegue "
        "conferir o seu intervalo")
    assert abs(calculo.estimativa - 0.7167) < 1e-3, (
        f"a taxa da demonstração deu {calculo.estimativa:.4f}; a variante A "
        "acerta 43 de 60 (0,7167)")
    assert abs(calculo.inferior - 0.6000) < 1e-3, (
        f"o limite inferior deu {calculo.inferior:.4f}; com a semente "
        "20260901 o esperado é 0,6000")
    assert abs(calculo.superior - 0.8333) < 1e-3, (
        f"o limite superior deu {calculo.superior:.4f}; o esperado é 0,8333")


def test_os_numeros_da_metade_sistematica_da_demo():
    _, vetores = esqueleto.carregar_demo()
    metade_a = esqueleto.intervalo_da_variante(
        esqueleto.primeira_metade(vetores[0]))
    assert abs(metade_a.largura - 0.3333) < 1e-3, (
        f"a largura da metade deu {metade_a.largura:.4f}; o esperado com a "
        "semente 20260901 é 0,3333")


def test_a_metade_e_a_amostra_sistematica_das_linhas():
    metade = esqueleto.primeira_metade(DEMO_A)
    assert metade is not None, "a TAREFA 2 ainda está em branco"
    assert len(metade) == len(DEMO_A) // 2 == 30
    assert np.array_equal(metade, DEMO_A[::2]), (
        "a metade não é a amostra sistemática (linhas alternadas) — ela "
        "precisa ser determinística para o professor conferir")


def test_a_razao_das_larguras_e_largura_sobre_largura():
    razao = esqueleto.razao_de_larguras(0.20, 0.30)
    assert razao is not None, "a TAREFA 3 ainda está em branco"
    assert abs(razao - 1.5) < 1e-12, (
        f"a razão deu {razao}; largura da metade dividido pela largura "
        "do inteiro")


def test_a_razao_media_da_demo_fica_perto_de_raiz_de_dois():
    _, vetores = esqueleto.carregar_demo()
    razoes = []
    for coluna in vetores:
        inteiro = esqueleto.intervalo_da_variante(coluna)
        metade = esqueleto.intervalo_da_variante(
            esqueleto.primeira_metade(coluna))
        razoes.append(esqueleto.razao_de_larguras(inteiro.largura,
                                                  metade.largura))
    media = sum(razoes) / len(razoes)
    assert 1.2 < media < 1.65, (
        f"a razão média das larguras foi {media:.2f}; com metade dos casos "
        "ela deve ficar perto de raiz de dois (1,41), não perto de 2")


# --- as anotações ------------------------------------------------------------

def _conteudo_real(texto: str) -> str:
    return re.sub(r"[_.\-]+", " ", texto).strip()


def _respostas_em(bloco: str) -> list[str]:
    respostas, capturando, atual = [], False, []
    for linha in bloco.splitlines():
        tira = linha.strip()
        if tira == "R:" or tira.startswith("R: "):
            if capturando:
                respostas.append(" ".join(atual))
            capturando, atual = True, []
            mesma_linha = tira[2:].strip()
            if mesma_linha:
                atual.append(mesma_linha)
        elif capturando:
            if tira:
                atual.append(tira)
            else:
                respostas.append(" ".join(atual))
                capturando = False
    if capturando:
        respostas.append(" ".join(atual))
    return respostas


def verificar(caminho: str | Path = "anotacoes-intervalo.md") -> list[str]:
    """A lista de pendências; lista vazia = critério do slide 20 cumprido."""
    arquivo = Path(caminho)
    if not arquivo.is_file():
        return [
            f"Não existe {arquivo} — rode primeiro python esqueleto.py "
            "(com o seu acertos.csv ou com --demo), responda as quatro "
            "perguntas e rode este teste de novo."
        ]
    texto = arquivo.read_text(encoding="utf-8")
    problemas = []
    if "intervalo 95%" not in texto or "largura" not in texto:
        problemas.append(
            "as larguras não estão no arquivo — o anotações-intervalo.md "
            "precisa vir do esqueleto")
    if "semente" not in texto:
        problemas.append(
            "a semente não está registrada — o passo 5 do slide 20 exige "
            "que ela viaje com o resultado")
    inicio = texto.find("**1.")
    respostas = _respostas_em(texto[inicio:]) if inicio >= 0 else []
    if len(respostas) < 4 or not all(_conteudo_real(r) for r in respostas):
        problemas.append(
            "as quatro perguntas do slide 21 precisam de resposta escrita — "
            "a última delas em uma frase defensável")
    return problemas


def test_anotacoes_fechadas():
    problemas = verificar()
    assert not problemas, "pendências: " + " | ".join(problemas)


if __name__ == "__main__":
    alvo = sys.argv[1] if len(sys.argv) > 1 else "anotacoes-intervalo.md"
    problemas = verificar(alvo)
    if problemas:
        print(f"{alvo} ainda não está fechado — {len(problemas)} pendência(s):")
        for problema in problemas:
            print(f"  - {problema}")
        raise SystemExit(1)
    print(f"{alvo}: critério do slide 20 cumprido — intervalos calculados, "
          "semente registrada, comparação de largura com metade dos casos, "
          "quatro perguntas respondidas.")

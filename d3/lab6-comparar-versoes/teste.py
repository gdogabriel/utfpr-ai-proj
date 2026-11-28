"""Testes do Laboratório 06 — a prova de que a comparação pareada está de pé.

Como usar (da pasta do laboratório, depois de preencher a conclusão):
    python teste.py                             # confere conclusao.md
    python teste.py outro-arquivo.md            # ou confere outro arquivo
    python -m pytest teste.py -q                # a mesma conferência pelo pytest

Três famílias:

  1. A TABELA — a sua contagem (TAREFA 1) sobre a demonstração devolve
     EXATAMENTE a tabela do slide 8 do D3-E4: 40/3/8/9;
  2. A DIFERENÇA — o vetor da TAREFA 2 soma o que a tabela diz (so_b −
     so_a), porque é sobre ele que roda o intervalo da diferença;
  3. A CONCLUSÃO — o critério dos slides 6 e 7: tabela montada, teste com
     a versão identificada, intervalo da diferença, e a frase escrita.

Se os testes falham citando `...` (Ellipsis), as TAREFAS ainda estão em
branco — esse é o estado de partida.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import numpy as np

_AQUI = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("esqueleto", _AQUI / "esqueleto.py")
esqueleto = importlib.util.module_from_spec(_spec)
sys.modules["esqueleto"] = esqueleto
_spec.loader.exec_module(esqueleto)  # type: ignore[union-attr]

# A demonstração do kit: 60 casos com a composição do slide 8 do D3-E4.
NOME_A, NOME_B, DEMO_A, DEMO_B = esqueleto.carregar_demo()


# --- 1. a tabela -------------------------------------------------------------

def test_a_sua_tabela_reproduz_o_slide_8():
    tabela = esqueleto.tabela_de_contingencia(DEMO_A, DEMO_B)
    assert tabela is not None, "a TAREFA 1 ainda está em branco"
    assert (tabela.ambos_acertam, tabela.so_a, tabela.so_b,
            tabela.ambos_erram) == (40, 3, 8, 9), (
        f"a sua contagem deu {tabela.ambos_acertam}/{tabela.so_a}/"
        f"{tabela.so_b}/{tabela.ambos_erram}; a tabela do slide 8 do D3-E4 "
        "é 40/3/8/9 — conte caso a caso na ordem dos vetores")


def test_a_sua_tabela_confere_com_o_kit():
    tabela = esqueleto.tabela_de_contingencia(DEMO_A, DEMO_B)
    comparacao = esqueleto.comparar(DEMO_A, DEMO_B)
    assert tabela == comparacao.tabela, (
        "a sua contagem divergiu da do kit — o teste roda sobre a contagem "
        "certa; a sua precisa conferir com ela")


def test_as_taxas_da_tabela_sao_as_do_slide():
    tabela = esqueleto.tabela_de_contingencia(DEMO_A, DEMO_B)
    assert abs(tabela.taxa_a - 43 / 60) < 1e-12
    assert abs(tabela.taxa_b - 48 / 60) < 1e-12


# --- 2. a diferença -------------------------------------------------------------

def test_o_vetor_da_diferenca_soma_so_b_menos_so_a():
    diferencas = esqueleto.diferenca_por_caso(DEMO_A, DEMO_B)
    assert diferencas is not None, "a TAREFA 2 ainda está em branco"
    assert np.array_equal(np.asarray(diferencas),
                          np.asarray(DEMO_B) - np.asarray(DEMO_A)), (
        "o vetor da diferença não é B − A caso a caso")
    assert int(np.sum(diferencas)) == 5, (
        "a soma da diferença deve ser so_b − so_a = 8 − 3 = 5 — é a diferença "
        "que o intervalo mede")


# --- 3. a conclusão ---------------------------------------------------------------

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


def verificar(caminho: str | Path = "conclusao.md") -> list[str]:
    """A lista de pendências; lista vazia = critério dos slides 6 e 7."""
    arquivo = Path(caminho)
    if not arquivo.is_file():
        return [
            f"Não existe {arquivo} — rode primeiro python esqueleto.py "
            "(com os seus vetores ou com --demo), escreva a frase e rode "
            "este teste de novo."
        ]
    texto = arquivo.read_text(encoding="utf-8")
    problemas = []
    if "40" not in texto or "pares discordantes" not in texto:
        problemas.append(
            "os quatro números da tabela não estão no arquivo — o "
            "conclusao.md precisa vir do esqueleto (slide 6, passo 5)")
    if "binomial_exato" not in texto and "qui_quadrado_aproximado" not in texto:
        problemas.append(
            "a versão do teste não está identificada no arquivo — o slide 6 "
            "manda conferir se o teste foi o exato ou o aproximado")
    if "intervalo da diferença" not in texto:
        problemas.append(
            "o intervalo da DIFERENÇA não está no arquivo (slide 6, passo 4)")
    respostas = _respostas_em(texto)
    if len(respostas) < 1 or not any(_conteudo_real(r) for r in respostas):
        problemas.append(
            "a frase de conclusão defensável (slide 10) não foi escrita — "
            "as quatro peças: diferença com unidade, intervalo com nível, "
            "conjunto e obtenção, e o que permite decidir")
    return problemas


def test_conclusao_fechada():
    problemas = verificar()
    assert not problemas, "pendências: " + " | ".join(problemas)


if __name__ == "__main__":
    alvo = sys.argv[1] if len(sys.argv) > 1 else "conclusao.md"
    problemas = verificar(alvo)
    if problemas:
        print(f"{alvo} ainda não está fechado — {len(problemas)} pendência(s):")
        for problema in problemas:
            print(f"  - {problema}")
        raise SystemExit(1)
    print(f"{alvo}: critério dos slides 6 e 7 cumprido — tabela montada, "
          "teste com a versão identificada, intervalo da diferença e frase "
          "de conclusão escrita.")

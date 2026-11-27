"""Laboratório 05 — o intervalo do meu número.

O que falta para a sua taxa de acerto virar um intervalo de confiança
cabe em três TAREFAS pequenas — a conta em si é o `reamostragem.py` do kit
(o `comum/` do pacote), as oito linhas do slide 19 do D3-E3. Ninguém
reimplementa reamostragem aqui.

Como usar:
    1. complete as TAREFAS 1, 2 e 3;
    2. rode sobre o SEU vetor de acertos (uma linha por caso, uma coluna
       por variante, 0 errou / 1 acertou):

           python esqueleto.py caminho/do/acertos.csv

    3. sem o seu conjunto ainda? rode com a demonstração do kit:

           python esqueleto.py --demo

    4. o programa escreve `anotacoes-intervalo.md` com os números prontos
       (larguras, razão da metade e a SEMENTE registrada — slide 20,
       passo 5); responda as quatro perguntas dele e confira:

           python teste.py

A semente é fixa e aparece na saída: sem ela o professor não confere o
intervalo que você reportou (regra do curso: todo número é reproduzível).
"""

import argparse
import csv
import sys
from pathlib import Path

import numpy as np

_AQUI = Path(__file__).resolve().parent
for _caminho in (_AQUI / "comum", _AQUI.parent / "comum"):
    if (_caminho / "reamostragem.py").is_file():
        sys.path.insert(0, str(_caminho))
        break
else:
    raise SystemExit(
        "Não encontrei o comum/ do kit (reamostragem.py) nem ao lado deste "
        "arquivo nem na pasta de cima — extraia o pacote inteiro, com a "
        "pasta comum/ que viaja junto.")

from reamostragem import intervalo  # noqa: E402  (o kit do B01 — não reimplementar)

SEMENTE = 20260901
NIVEL = 0.95
RAIZ_DE_DOIS = 2.0 ** 0.5


def carregar(caminho: str):
    """Lê o arquivo de acertos: uma linha por caso, uma coluna por
    variante, com 0 (errou) ou 1 (acertou)."""
    caminho_ = Path(caminho)
    if not caminho_.is_file():
        raise SystemExit(
            f"Não encontrei {caminho}. Rode apontando o seu arquivo de "
            "acertos (uma linha por caso, uma coluna por variante, valores "
            "0/1) ou use a demonstração do kit: python esqueleto.py --demo")
    with caminho_.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo)
        nomes = next(leitor, [])
        linhas = [linha + [""] * (len(nomes) - len(linha)) for linha in leitor]
    if not nomes or not linhas:
        raise SystemExit(
            f"{caminho} está sem cabeçalho ou sem linhas — não há o que "
            "reamostrar.")
    vetores = []
    for i, nome in enumerate(nomes):
        valores = [linha[i].strip() for linha in linhas]
        ruins = [v for v in valores if v not in ("0", "1")]
        if ruins:
            raise SystemExit(
                f"a coluna {nome!r} tem valores que não são 0 nem 1 "
                f"(ex.: {ruins[0]!r}) — o vetor de acertos tem um valor por "
                "caso; métrica contínua usa o mesmo kit com outra estatística.")
        vetores.append(np.array([float(v) for v in valores]))
    return nomes, vetores


def carregar_demo():
    """O par de demonstração do kit (60 casos, a tabela do slide 8 do
    D3-E4), embaralhado com semente fixa para as duas metades terem
    acertos e erros — a mesma permutação para as duas variantes, para o
    pareado continuar pareado."""
    from demonstracao import VETOR_A, VETOR_B, SEMENTE_DE_DEMONSTRACAO
    rng = np.random.default_rng(SEMENTE_DE_DEMONSTRACAO)
    ordem = rng.permutation(len(VETOR_A))
    a = np.asarray(VETOR_A, dtype=float)[ordem]
    b = np.asarray(VETOR_B, dtype=float)[ordem]
    return ["variante_a", "variante_b"], [a, b]


# =============================================================================
# TAREFA 1 — o intervalo da taxa da variante: UMA chamada ao kit do B01,
# passando a semente fixa deste laboratório (slide 20, passo 5).
def intervalo_da_variante(coluna):
    ...


# TAREFA 2 — a metade dos casos do passo 4: metade SISTEMÁTICA (as linhas
# alternadas), que mistura acertos e erros mesmo que o arquivo esteja
# ordenado por resultado — e é determinística, para o professor conferir.
def primeira_metade(coluna):
    ...


# TAREFA 3 — o fator de crescimento da largura: largura da metade dividido
# pela largura do conjunto inteiro. O slide 15 prevê um valor próximo de
# raiz de dois (1,4142) — e não o dobro.
def razao_de_larguras(largura_inteira, largura_metade):
    ...
# =============================================================================


def main():
    parser = argparse.ArgumentParser(
        description="O intervalo do meu número (slide 20 do D3-E3).")
    parser.add_argument("conjunto", nargs="?", default="acertos.csv",
                        help="arquivo de acertos (uma coluna por variante)")
    parser.add_argument("--demo", action="store_true",
                        help="usa a demonstração do kit (60 casos)")
    parser.add_argument("--saida", default="anotacoes-intervalo.md",
                        help="arquivo de anotações a escrever")
    argumentos = parser.parse_args()

    if argumentos.demo:
        nomes, vetores = carregar_demo()
        origem = "demonstração do kit (60 casos, tabela do slide 8 do D3-E4)"
    else:
        nomes, vetores = carregar(argumentos.conjunto)
        origem = str(argumentos.conjunto)

    if intervalo_da_variante(vetores[0]) is None:
        raise SystemExit(
            "As TAREFAS 1, 2 e 3 ainda estão em branco — procure a marca "
            "TAREFA no esqueleto.py e complete as três funções.")

    print("== Laboratório 05 — o intervalo do meu número")
    print(f"origem: {origem} · semente {SEMENTE} · nível {NIVEL}")
    print()

    resumo_inteiro, resumo_metade = {}, {}
    razoes = []
    for nome, coluna in zip(nomes, vetores):
        calculo = intervalo_da_variante(coluna)
        metade = primeira_metade(coluna)
        calculo_metade = intervalo_da_variante(metade)
        resumo_inteiro[nome] = (len(coluna), calculo)
        resumo_metade[nome] = (len(metade), calculo_metade)
        razao = razao_de_larguras(calculo.largura, calculo_metade.largura)
        razoes.append(razao)
        print(f"{nome}:")
        print(f"  inteiro ({len(coluna)} casos): taxa "
              f"{calculo.estimativa:.4f} · intervalo "
              f"[{calculo.inferior:.4f}; {calculo.superior:.4f}] · largura "
              f"{calculo.largura:.4f}")
        print(f"  metade   ({len(metade)} casos): taxa "
              f"{calculo_metade.estimativa:.4f} · intervalo "
              f"[{calculo_metade.inferior:.4f}; {calculo_metade.superior:.4f}]"
              f" · largura {calculo_metade.largura:.4f}")
        print(f"  a largura cresceu ×{razao:.2f}")
        print()

    media_das_razoes = sum(razoes) / len(razoes)
    print(f"razão média das larguras: ×{media_das_razoes:.2f} — perto de "
          f"raiz de dois ({RAIZ_DE_DOIS:.4f}), e não do dobro: é o erro "
          "padrão encolhendo com a raiz de n (slide 15)")
    print()

    saida = Path(argumentos.saida)
    if saida.name == "anotacoes-intervalo.md" and saida.exists():
        alternativa = saida.with_name("anotacoes-intervalo-novo.md")
        destino, aviso = alternativa, (
            f"{saida} já existe e foi PRESERVADO; as medidas novas estão em "
            f"{alternativa}.")
    else:
        destino, aviso = saida, ""
    destino.write_text(_documento(origem, nomes, resumo_inteiro,
                                  resumo_metade, media_das_razoes),
                       encoding="utf-8", newline="\n")
    if aviso:
        print(aviso)
    print(f"anotações: {destino} — os números já estão lá (com a semente); "
          "responda as quatro perguntas e rode python teste.py")


def _documento(origem, nomes, resumo_inteiro, resumo_metade, media_razoes):
    partes = [
        "# Anotações — Laboratório 05, o intervalo do meu número",
        "",
        f"Origem: {origem} · semente {SEMENTE} · nível {NIVEL} — o passo 5",
        "do slide 20, registrado sem ninguém copiar nada à mão.",
        "",
        "| variante | casos | taxa | intervalo 95% | largura |",
        "|---|---:|---:|---|---:|",
    ]
    for nome in nomes:
        n, calculo = resumo_inteiro[nome]
        partes.append(
            f"| {nome} | {n} | {calculo.estimativa:.4f} | "
            f"[{calculo.inferior:.4f}; {calculo.superior:.4f}] | "
            f"{calculo.largura:.4f} |")
        n_m, metade = resumo_metade[nome]
        partes.append(
            f"| {nome} (metade) | {n_m} | {metade.estimativa:.4f} | "
            f"[{metade.inferior:.4f}; {metade.superior:.4f}] | "
            f"{metade.largura:.4f} |")

    partes += [
        "",
        "A largura com metade dos casos cresceu, para cada variante; a "
        f"razão média foi ×{media_razoes:.2f}, perto de raiz de dois "
        f"({RAIZ_DE_DOIS:.4f}) — e não perto do dobro: é o erro padrão "
        "encolhendo com a raiz de n (slide 15). A razão de CADA variante "
        "oscila em volta do valor previsto, porque percentil de reamostragem "
        "em dados de 0 e 1 anda em degraus.",
        "",
        "## As quatro perguntas do slide 21",
        "",
        "**1. Qual a largura do intervalo da sua métrica principal?**",
        "",
        "R:",
        "",
        "**2. Os intervalos das duas variantes se sobrepõem?**",
        "",
        "R:",
        "",
        "**3. Com metade dos casos, quanto a largura cresceu?**",
        "",
        "R:",
        "",
        "**4. O que essa largura permite afirmar ao seu cliente?**",
        "",
        "R:",
        "",
    ]
    return "\n".join(partes)


if __name__ == "__main__":
    main()

"""Laboratório 06 — meu agente melhorou?

É o laboratório que responde à pergunta aberta no primeiro slide da
disciplina. O teste pareado e a reamostragem são o kit do B01 (`comum/`,
os módulos `comparar.py` e `reamostragem.py`); o que falta é o SEU:
montar a tabela de contingência (slide 8 do D3-E4) e construir o vetor
da DIFERENÇA — que é o que o intervalo desta manhã mede.

Como usar:
    1. complete as TAREFAS 1 e 2;
    2. rode sobre as SUAS duas variantes (uma linha por caso, uma coluna
       por variante, 0 errou / 1 acertou):

           python esqueleto.py caminho/do/acertos.csv

    3. sem os dois vetores ainda? rode a demonstração (a tabela do slide 8):

           python esqueleto.py --demo

    4. o programa imprime a tabela, o teste usado (EXATO ou APROXIMADO, e
       por quê), o intervalo da DIFERENÇA e o desfecho do slide 9 — e
       escreve `conclusao.md` com os números prontos; escreva nele a sua
       frase de conclusão defensável (slide 10) e confira:

           python teste.py

A semente é fixa e aparece na saída. A saída diz qual versão do teste
rodou — o slide 6 manda conferir, e conferir exige que a escolha esteja
escrita.
"""

import argparse
import csv
import sys
from pathlib import Path

import numpy as np

_AQUI = Path(__file__).resolve().parent
for _caminho in (_AQUI / "comum", _AQUI.parent / "comum"):
    if (_caminho / "comparar.py").is_file() and (_caminho / "reamostragem.py").is_file():
        sys.path.insert(0, str(_caminho))
        break
else:
    raise SystemExit(
        "Não encontrei o comum/ do kit (comparar.py e reamostragem.py) nem "
        "ao lado deste arquivo nem na pasta de cima — extraia o pacote "
        "inteiro, com a pasta comum/ que viaja junto.")

from comparar import APROXIMADO, EXATO, LIMIAR_EXATO, TabelaDeContingencia, comparar  # noqa: E402
from reamostragem import intervalo  # noqa: E402
from demonstracao import VETOR_A, VETOR_B  # noqa: E402

# Emojis e acentos precisam sobreviver ao console do Windows mesmo quando a
# saída é redirecionada para arquivo (o PowerShell às vezes usa cp1252 aí).
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SEMENTE = 20260901
NIVEL = 0.95
LIMIAR_DE_DECISAO = 0.05


def carregar(caminho: str):
    """Lê o arquivo de acertos: uma linha por caso, uma coluna por
    variante, com 0 (errou) ou 1 (acertou) — as DUAS variantes sobre os
    MESMOS casos, na mesma ordem (o desenho pareado do slide 5)."""
    caminho_ = Path(caminho)
    if not caminho_.is_file():
        raise SystemExit(
            f"Não encontrei {caminho}. Rode apontando o seu arquivo de "
            "acertos (uma linha por caso, uma coluna por variante) ou use "
            "a demonstração do kit: python esqueleto.py --demo")
    with caminho_.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo)
        nomes = next(leitor, [])
        linhas = [linha + [""] * (len(nomes) - len(linha)) for linha in leitor]
    if len(nomes) < 2 or not linhas:
        raise SystemExit(
            f"{caminho} precisa de DUAS colunas de variantes (o pareado "
            "compara duas versões sobre os mesmos casos) e linhas de dados.")
    colunas = []
    for i, nome in enumerate(nomes[:2]):
        valores = [linha[i].strip() for linha in linhas]
        ruins = [v for v in valores if v not in ("0", "1")]
        if ruins:
            raise SystemExit(
                f"a coluna {nome!r} tem valores que não são 0 nem 1 "
                f"(ex.: {ruins[0]!r}) — o teste pareado compara acerto e "
                "erro, caso a caso.")
        colunas.append([int(v) for v in valores])
    return nomes[0], nomes[1], colunas[0], colunas[1]


def carregar_demo():
    """O par de demonstração do kit: 60 casos com a tabela EXATA do
    slide 8 do D3-E4 (40/3/8/9), na ordem da composição."""
    return "variante_a", "variante_b", list(VETOR_A), list(VETOR_B)


# =============================================================================
# TAREFA 1 — monte a tabela de contingência (slide 8 do D3-E4): conte os
# casos em que as duas acertam, em que só a A acerta, em que só a B acerta
# e em que as duas erram — e devolva o TabelaDeContingencia do kit.
# (quatro contagens; as duas variantes estão na mesma ordem, caso a caso)
def tabela_de_contingencia(vetor_a, vetor_b):
    ...


# TAREFA 2 — o vetor da DIFERENÇA caso a caso: 1 quando a B acerta e a A
# erra, −1 quando o contrário, 0 quando concordam. É SOBRE este vetor que
# roda o intervalo — e não sobre os dois vetores separados (slide 17 do E3).
def diferenca_por_caso(vetor_a, vetor_b):
    ...
# =============================================================================


def _desfecho(inferior, superior):
    """O desfecho do slide 9 do D3-E4, com o que cada um permite."""
    if inferior > 0:
        return ("INTERVALO TODO POSITIVO — a diferença é consistente com "
                "melhoria: trocar de versão, se o custo compensar.")
    if superior < 0:
        return ("INTERVALO TODO NEGATIVO — a diferença é consistente com "
                "piora: descartar a variante.")
    return ("O INTERVALO INCLUI O ZERO — os dados são compatíveis com não "
            "haver diferença: não trocar de versão; decidir se vale ampliar "
            "o conjunto. (incluir o zero NÃO prova que as versões são "
            "iguais — com esta amostra, não se distingue.)")


def main():
    parser = argparse.ArgumentParser(
        description="Meu agente melhorou? (slides 6 e 7 do D3-E4).")
    parser.add_argument("conjunto", nargs="?", default="acertos.csv",
                        help="arquivo de acertos (duas colunas de variantes)")
    parser.add_argument("--demo", action="store_true",
                        help="a demonstração do kit (tabela do slide 8)")
    parser.add_argument("--poucos", action="store_true",
                        help="o par com menos de dez discordâncias (dados/)")
    parser.add_argument("--muitos", action="store_true",
                        help="o par com mais de vinte e cinco discordâncias (dados/)")
    parser.add_argument("--saida", default="conclusao.md",
                        help="arquivo de conclusão a escrever")
    argumentos = parser.parse_args()

    if argumentos.demo:
        nome_a, nome_b, vetor_a, vetor_b = carregar_demo()
        origem = "demonstração do kit (60 casos, tabela do slide 8 do D3-E4)"
    elif argumentos.poucos:
        nome_a, nome_b, vetor_a, vetor_b = carregar(
            _AQUI / "dados" / "acertos-poucos-discordantes.csv")
        origem = "par de demonstração com poucas discordâncias (dados/)"
    elif argumentos.muitos:
        nome_a, nome_b, vetor_a, vetor_b = carregar(
            _AQUI / "dados" / "acertos-muitos-discordantes.csv")
        origem = "par de demonstração com muitas discordâncias (dados/)"
    else:
        nome_a, nome_b, vetor_a, vetor_b = carregar(argumentos.conjunto)
        origem = str(argumentos.conjunto)

    teste = comparar(vetor_a, vetor_b)

    minha_tabela = tabela_de_contingencia(vetor_a, vetor_b)
    if minha_tabela is None:
        print("AVISO: a TAREFA 1 (a sua contagem) está em branco — o teste "
              "do kit segue; complete a sua para conferir.")
    elif minha_tabela != teste.tabela:
        print(f"AVISO: a SUA contagem deu {minha_tabela.ambos_acertam}/"
              f"{minha_tabela.so_a}/{minha_tabela.so_b}/"
              f"{minha_tabela.ambos_erram} e a do kit deu "
              f"{teste.tabela.ambos_acertam}/{teste.tabela.so_a}/"
              f"{teste.tabela.so_b}/{teste.tabela.ambos_erram} — confira as "
              "quatro contagens antes de seguir.")
    else:
        print("sua contagem (TAREFA 1) confere com a do kit.")
    print()

    diferencas = diferenca_por_caso(vetor_a, vetor_b)
    if diferencas is None:
        raise SystemExit(
            "A TAREFA 2 está em branco — o intervalo da diferença precisa "
            "do vetor da diferença (procure a TAREFA 2 no esqueleto.py).")

    calculo = intervalo(diferencas, nivel=NIVEL, semente=SEMENTE)

    print("== Laboratório 06 — meu agente melhorou?")
    print(f"origem: {origem} · {teste.tabela.casos} casos pareados · "
          f"semente {SEMENTE}")
    print()
    print("tabela de contingência (slide 8 do D3-E4):")
    print(teste.tabela.como_tabela())
    print()
    favoraveis_b, favoraveis_a = teste.tabela.so_b, teste.tabela.so_a
    print(f">>> pares discordantes: {teste.discordantes} "
          f"({favoraveis_b} favoráveis a {nome_b}, {favoraveis_a} "
          f"favoráveis a {nome_a}) <<<")
    print()
    if teste.teste == EXATO:
        escolha = (f"BINOMIAL EXATO — {teste.discordantes} pares "
                   f"discordantes < {LIMIAR_EXATO} (o limite da aproximação; "
                   "slide 31 do D3-E3 e pesquisa P02)")
    else:
        escolha = (f"QUI-QUADRADO APROXIMADO — {teste.discordantes} pares "
                   f"discordantes ≥ {LIMIAR_EXATO}: a aproximação é "
                   "confiável neste regime")
    decisao = ("a diferença NÃO se distingue do acaso"
               if teste.p_valor >= LIMIAR_DE_DECISAO
               else "a diferença é difícil de explicar por acaso")
    casos_de_diferenca = round(teste.diferenca * teste.tabela.casos)
    print(f"teste pareado: {escolha}")
    print(f"               p = {teste.p_valor:.4f} → {decisao} "
          f"(limiar {LIMIAR_DE_DECISAO})")
    print(f"tamanho de efeito: {casos_de_diferenca:+d} casos para {nome_b} "
          f"(B − A) = {teste.diferenca * 100:+.2f} pontos percentuais")
    print()
    print(f"intervalo da DIFERENÇA (reamostragem do kit, semente {SEMENTE}, "
          f"nível {NIVEL}): [{calculo.inferior * 100:+.2f}; "
          f"{calculo.superior * 100:+.2f}] pontos percentuais")
    print("⚠ este intervalo é da DIFERENÇA — não são dois intervalos "
          "separados: sobreposição entre intervalos não decide nada "
          "(slide 17 do D3-E3).")
    print()
    print(f"desfecho (slide 9 do D3-E4): {_desfecho(calculo.inferior, calculo.superior)}")
    print()

    saida = Path(argumentos.saida)
    if saida.name == "conclusao.md" and saida.exists():
        alternativa = saida.with_name("conclusao-nova.md")
        destino, aviso = alternativa, (
            f"{saida} já existe e foi PRESERVADO; os números novos estão em "
            f"{alternativa}.")
    else:
        destino, aviso = saida, ""
    destino.write_text(
        _documento(origem, nome_a, nome_b, teste, calculo),
        encoding="utf-8", newline="\n")
    if aviso:
        print(aviso)
    print(f"conclusão: {destino} — os números da frase já estão lá; "
          "escreva a frase de conclusão defensável e rode python teste.py")


def _documento(origem, nome_a, nome_b, teste, calculo):
    desfecho = _desfecho(calculo.inferior, calculo.superior)
    casos = teste.tabela.casos
    return "\n".join([
        "# Conclusão — meu agente melhorou? (Laboratório 06)",
        "",
        f"Conjunto: {origem} · {casos} casos pareados · semente {SEMENTE}",
        "",
        "Os números que a frase precisa (slide 10 do D3-E4), já medidos:",
        "",
        "- tabela (slide 8): ambos acertam "
        f"{teste.tabela.ambos_acertam}; só {nome_a} {teste.tabela.so_a}; "
        f"só {nome_b} {teste.tabela.so_b}; ambos erram "
        f"{teste.tabela.ambos_erram}",
        f"- pares discordantes: {teste.discordantes} "
        f"({teste.tabela.so_b} favoráveis a {nome_b}, "
        f"{teste.tabela.so_a} favoráveis a {nome_a})",
        f"- teste pareado: {teste.teste} (p = {teste.p_valor:.4f}) — "
        f"escolhido porque {teste.discordantes} "
        f"{'<' if teste.teste == EXATO else '≥'} {LIMIAR_EXATO} discordantes",
        f"- diferença observada: {nome_b} {teste.diferenca * 100:+.2f} "
        f"pontos percentuais sobre {nome_a}",
        f"- intervalo da diferença, {NIVEL * 100:.0f}%: "
        f"[{calculo.inferior * 100:+.2f}; {calculo.superior * 100:+.2f}] pontos",
        f"- desfecho (slide 9): {desfecho}",
        "",
        "## A frase de conclusão defensável (slide 10)",
        "",
        "As quatro peças: (1) a diferença observada, com a unidade; (2) o",
        "intervalo, com o nível; (3) sobre quantos casos, e como obtidos;",
        "(4) o que isso permite ou não permite decidir. O formato está no",
        "slide 11. Escreva a SUA frase, com os números acima:",
        "",
        "R:",
        "",
    ])


if __name__ == "__main__":
    main()

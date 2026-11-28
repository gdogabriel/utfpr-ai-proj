"""conferir-entrega.py — o que falta na N2, com o comando de cada falta.

Rode na raiz do SEU repositório (ou aponte a raiz no primeiro argumento):

    python conferir-entrega.py
    python conferir-entrega.py caminho/do/repositorio

Procura os itens da entrega final, roda os seus testes e imprime, para
cada item, ✅ ou ❌ com O QUE FAZER — não só o que falta. Sai com código
0 apenas quando está tudo de pé.

O que é conferido, item a item (conforme o enunciado da N2):

  1. `protocolo-avaliacao.md` com as oito seções — incluindo a seção
     OBRIGATÓRIA de unidade experimental, com as três declarações;
  2. o notebook da comparação executada — células RODADAS, não só
     escritas;
  3. o `acertos.csv` das duas variantes: uma linha por caso, uma coluna
     por variante, 0 errou / 1 acertou, com os ≥ 60 casos da AO1;
  4. a frase de conclusão escrita — no `conclusao.md` do laboratório ou
     na seção de critério de decisão do protocolo;
  5. o pytest do repositório, ao final.

Este verificador não exige rede e não precisa de chave nenhuma. O prazo
desta entrega está na tarefa do Moodle, onde você entrega — nada aqui é
data.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

# Emojis e acentos precisam sobreviver ao console do Windows mesmo quando a
# saída é redirecionada para arquivo (o PowerShell às vezes usa cp1252 aí).
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IGNORAR = {".venv", "venv", "__pycache__", ".git", ".pytest_cache",
           ".ruff_cache", "node_modules", ".idea", ".vscode"}

GUIA_DE_RESPOSTA = "[responda aqui]"

SECOES_DO_PROTOCOLO = [
    ("métrica primária", "1. Métrica primária"),
    ("métrica secundária|custo", "2. Métricas secundárias"),
    ("unidade experimental", "3. Unidade experimental"),
    ("conjunto de avaliação", "4. Conjunto de avaliação"),
    ("procedimento de comparação|comparação", "5. Procedimento de comparação"),
    ("tamanho de amostra", "6. Tamanho de amostra"),
    ("critério de decisão|decisão", "7. Critério de decisão"),
    ("riscos de medição|riscos", "8. Riscos de medição"),
]

DECLARACOES_DA_UNIDADE = [
    ("unidade experimental", "a unidade experimental declarada"),
    ("pseudorreplicação", "a declaração de que pseudorreplicação é falha fatal"),
    ("média|maioria", "o como as repetições são combinadas (média ou maioria)"),
]


def _procurar(raiz: Path, nome: str) -> list[Path]:
    """Procura um arquivo por nome (exato), sem descer nas pastas de ruído."""
    achados: list[Path] = []
    if not raiz.is_dir():
        return achados
    pilha = [raiz]
    while pilha and len(achados) < 20:
        atual = pilha.pop()
        try:
            entradas = sorted(atual.iterdir())
        except OSError:
            continue
        for entrada in entradas:
            if entrada.name in IGNORAR or entrada.name.startswith("."):
                continue
            if entrada.is_dir():
                pilha.append(entrada)
            elif entrada.name.lower() == nome:
                achados.append(entrada)
    return achados


def _procurar_por_pedaco(raiz: Path, pedaco: str, sufixo: str) -> list[Path]:
    """Procura arquivos cujo NOME contém o pedaço, fora das pastas de ruído."""
    achados: list[Path] = []
    if not raiz.is_dir():
        return achados
    pilha = [raiz]
    while pilha:
        atual = pilha.pop()
        try:
            entradas = sorted(atual.iterdir())
        except OSError:
            continue
        for entrada in entradas:
            if entrada.name in IGNORAR or entrada.name.startswith("."):
                continue
            if entrada.is_dir():
                pilha.append(entrada)
            elif (entrada.suffix.lower() == sufixo
                    and pedaco in entrada.name.lower()):
                achados.append(entrada)
    return achados


def _md_da_entrega(raiz: Path, pedaco: str) -> list[Path]:
    """Arquivos .md da árvore do aluno — EXCETO os deste pacote: o modelo
    que aqui veio (protocolo-avaliacao-modelo.md) é gabarito para
    preencher, e contá-lo como entrega seria responder ❌ com ✅."""
    pacote = Path(__file__).resolve().parent
    return [caminho for caminho in _procurar_por_pedaco(raiz, pedaco, ".md")
            if caminho.resolve().parent != pacote]


# --------------------------------------------------------------------------
# As verificações — cada uma devolve (ok, mensagem)
# --------------------------------------------------------------------------

def verificar_protocolo(raiz: Path) -> tuple[bool, str]:
    achados = _md_da_entrega(raiz, "protocolo-avaliacao")
    achados = [c for c in achados if "modelo" not in c.name.lower()]
    if not achados:
        return False, (
            "falta o `protocolo-avaliacao.md` — o documento normativo do "
            "projeto. O que fazer: copie o `protocolo-avaliacao-modelo.md` "
            "DESTE pacote para a raiz do repositório como "
            "`protocolo-avaliacao.md` e preencha as oito seções.")
    caminho = achados[0]
    corpo = caminho.read_text(encoding="utf-8", errors="replace").lower()
    presentes = sum(1 for chave, _ in SECOES_DO_PROTOCOLO
                    if any(pedaco in corpo for pedaco in chave.split("|")))
    faltando = [rotulo for chave, rotulo in SECOES_DO_PROTOCOLO
                if not any(pedaco in corpo for pedaco in chave.split("|"))]
    if presentes < 8:
        return False, (
            f"o `protocolo-avaliacao.md` tem {presentes} das 8 seções; "
            f"faltam: {', '.join(faltando)}. O que fazer: complete as "
            "seções no modelo DESTE pacote — cada uma tem as perguntas "
            "que guiam a resposta.")
    guias = corpo.count(GUIA_DE_RESPOSTA)
    if guias:
        return False, (
            f"o `protocolo-avaliacao.md` ainda tem {guias} lugar(es) de "
            "resposta em branco. O que fazer: responda nos colchetes e "
            "apague cada " + GUIA_DE_RESPOSTA + " conforme responde — as "
            "perguntas ficam.")
    faltando_declaracoes = [o_que for chave, o_que in DECLARACOES_DA_UNIDADE
                            if not any(pedaco in corpo
                                       for pedaco in chave.split("|"))]
    if faltando_declaracoes:
        return False, (
            "a seção obrigatória de unidade experimental está sem: "
            f"{'; '.join(faltando_declaracoes)}. O que fazer: traga as "
            "três declarações do modelo — unidade = caso, combinação das "
            "repetições declarada, pseudorreplicação é falha fatal.")
    return True, (f"`protocolo-avaliacao.md` com as 8 seções e a seção de "
                  f"unidade experimental ({caminho.relative_to(raiz)})")


def _notebook_executado(caminho: Path) -> bool:
    try:
        caderno = json.loads(caminho.read_text(encoding="utf-8",
                                               errors="replace"))
    except (json.JSONDecodeError, OSError):
        return False
    for celula in caderno.get("cells", []):
        if celula.get("cell_type") != "code":
            continue
        if celula.get("execution_count") is not None:
            return True
        if any(saida.get("source") or saida.get("data")
               for saida in celula.get("outputs", [])
               if isinstance(saida, dict)):
            return True
    return False


def verificar_notebook(raiz: Path) -> tuple[bool, str]:
    todos = _procurar_por_pedaco(raiz, "", ".ipynb")
    candidatos = [c for c in todos if not c.name.lower().startswith("01-eda")]
    if not candidatos:
        if todos:
            return False, (
                "só encontrei o notebook da AED da D1 — falta o notebook "
                "da COMPARAÇÃO (a AO1 pede `notebooks/03-estatistica."
                "ipynb`). O que fazer: crie o notebook da AO1 com as duas "
                "variantes, o intervalo por reamostragem e a latência.")
        return False, (
            "falta o notebook da comparação executada (o anexo da N2). "
            "O que fazer: a AO1 pede `notebooks/03-estatistica.ipynb` "
            "com as duas variantes, o intervalo por reamostragem com a "
            "semente e a latência por p50/p95.")
    executados = [c for c in candidatos if _notebook_executado(c)]
    if not executados:
        caminho = candidatos[0]
        return False, (
            f"o notebook ({caminho.relative_to(raiz)}) não tem célula "
            "executada. O que fazer: rode de ponta a ponta (Kernel → "
            "Restart & Run All) e salve com as saídas — comparação não "
            "executada é comparação não entregue.")
    return True, (f"notebook com células executadas "
                  f"({executados[0].relative_to(raiz)})")


def _validar_acertos(caminho: Path) -> tuple[bool, str, int]:
    """(válido, mensagem do defeito, número de casos)"""
    try:
        with caminho.open(encoding="utf-8-sig", errors="replace",
                          newline="") as arquivo:
            linhas = [linha for linha in csv.reader(arquivo) if linha]
    except OSError as erro:
        return False, f"não consegui ler o arquivo ({erro})", 0
    if len(linhas) < 2:
        return False, "o arquivo não tem nenhuma linha de casos", 0
    cabecalho = [nome.strip() for nome in linhas[0]]
    if len(cabecalho) < 2:
        return False, ("o arquivo precisa de DUAS colunas de variantes "
                       "(uma linha por caso, uma coluna por variante)", 0)
    largura = len(cabecalho)
    casos = 0
    for numero, linha in enumerate(linhas[1:], start=2):
        if len(linha) != largura:
            return False, (f"a linha {numero} tem {len(linha)} valores, "
                           f"mas o cabeçalho tem {largura}", casos)
        if any(valor.strip() not in ("0", "1") for valor in linha):
            return False, (f"a linha {numero} tem valores que não são 0 "
                           "(errou) nem 1 (acertou)", casos)
        casos += 1
    return True, "", casos


def verificar_acertos(raiz: Path) -> tuple[bool, str]:
    # o nome do contrato é `acertos.csv` (AO1). Os `acertos-*-discordantes
    # .csv` são DEMONSTRAÇÃO do pacote D3-06 — contá-los como entrega
    # seria responder ❌ com ✅.
    candidatos = _procurar(raiz, "acertos.csv")
    if not candidatos:
        candidatos = [c for c in _procurar_por_pedaco(raiz, "acertos", ".csv")
                      if "discordantes" not in c.name.lower()
                      and "demo" not in c.name.lower()]
    if not candidatos:
        return False, (
            "falta o `acertos.csv` das duas variantes. O que fazer: avalie "
            "as DUAS variantes sobre os mesmos ≥ 60 casos e salve na raiz "
            "como `acertos.csv` — uma linha por caso, uma coluna por "
            "variante, com 0 (errou) e 1 (acertou); é o formato que os "
            "laboratórios 05 e 06 leem. Os `acertos-*-discordantes.csv` "
            "que vêm nos pacotes são demonstração e não valem como "
            "entrega.")
    melhor: tuple[bool, str, int, Path] | None = None
    for caminho in candidatos:
        valido, defeito, casos = _validar_acertos(caminho)
        if melhor is None or casos > melhor[2]:
            melhor = (valido, defeito, casos, caminho)
    assert melhor is not None
    valido, defeito, casos, caminho = melhor
    relativo = caminho.relative_to(raiz)
    if not valido:
        return False, (f"o `acertos.csv` ({relativo}) está com defeito: "
                       f"{defeito}. O que fazer: corrija o formato — uma "
                       "linha por caso, uma coluna por variante, só 0 e 1.")
    if casos < 60:
        return False, (
            f"o `acertos.csv` ({relativo}) tem {casos} casos — a AO1 pede "
            "≥ 60. O que fazer: amplie o conjunto (é o item 1 da AO1) e "
            "avalie as duas variantes sobre os mesmos casos.")
    return True, (f"`acertos.csv` com {casos} casos, duas variantes, só "
                  f"0/1 ({relativo})")


def verificar_frase(raiz: Path, protocolo_ok: Path | None) -> tuple[bool, str]:
    # os `solucao-*.md` são gabarito dos pacotes — contá-los como a frase
    # do aluno seria responder ❌ com ✅
    conclusoes = [c for c in _md_da_entrega(raiz, "concl")
                  if "modelo" not in c.name.lower()
                  and not c.name.lower().startswith("solucao")]
    for caminho in conclusoes:
        corpo = caminho.read_text(encoding="utf-8", errors="replace")
        limpo = corpo.replace(GUIA_DE_RESPOSTA, "").strip()
        tem_num = re.search(r"\d+([.,]\d+)?", limpo)
        if len(limpo) >= 200 and tem_num:
            return True, (f"frase de conclusão escrita "
                          f"({caminho.relative_to(raiz)})")
    if protocolo_ok is not None:
        corpo = protocolo_ok.read_text(encoding="utf-8", errors="replace")
        pedaco = re.split(r"crit[eé]rio de decis[aã]o", corpo,
                          flags=re.IGNORECASE)
        if len(pedaco) > 1:
            secao = pedaco[1]
            secao = re.split(r"\n#{1,6} ", secao)[0]
            secao = secao.replace(GUIA_DE_RESPOSTA, "").strip()
            secao = re.sub(r"<!--.*?-->", "", secao, flags=re.DOTALL)
            tem_num = re.search(r"\d+([.,]\d+)?", secao)
            if len(secao) >= 200 and tem_num:
                return True, ("frase de conclusão na seção de critério de "
                              f"decisão do protocolo "
                              f"({protocolo_ok.relative_to(raiz)})")
    return False, (
        "falta a frase de conclusão defensável (o produto do laboratório "
        "do segundo sábado). O que fazer: escreva a frase com as quatro "
        "peças do slide 10 — a diferença com a unidade, o intervalo com o "
        "nível, sobre quantos casos e como obtidos, e o que permite "
        "decidir — no `conclusao.md` do lab ou na seção 7 (critério de "
        "decisão) do `protocolo-avaliacao.md`.")


def rodar_pytest(raiz: Path) -> tuple[bool, str]:
    try:
        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"], cwd=str(raiz),
            capture_output=True, text=True, timeout=180,
            encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return False, ("o pytest não terminou em 3 minutos — confira se "
                       "algum teste chama a rede ou dorme.")
    ultima = (resultado.stdout + resultado.stderr).strip().splitlines()
    resumo = ultima[-1] if ultima else "(sem saída)"
    if resultado.returncode == 0 and "no tests ran" not in resumo:
        return True, f"pytest: {resumo}"
    if "no tests ran" in resumo:
        return False, ("nenhum teste foi encontrado no repositório. O que "
                       "fazer: os laboratórios da D3 trazem `teste.py` em "
                       "cada pacote — copie para o seu repositório e "
                       "adapte ao seu agente; teste que roda é parte do "
                       "contrato da D1.")
    return False, (f"pytest com falhas: {resumo}. O que fazer: rode "
                   "`python -m pytest -q` e leia o primeiro FAIL.")


def main(argv: list[str] | None = None) -> int:
    leitor = argparse.ArgumentParser(
        description="Confere os itens da N2 e diz o que fazer.")
    leitor.add_argument("raiz", nargs="?", default=None,
                        help="raiz do repositório (padrão: a pasta que "
                             "contém este pacote)")
    argumentos = leitor.parse_args(argv)
    if argumentos.raiz:
        raiz = Path(argumentos.raiz).resolve()
    else:
        # este script mora dentro do pacote extraído no repositório —
        # a raiz do repositório é o pai da pasta do pacote
        raiz = Path(__file__).resolve().parent.parent
    if not raiz.is_dir():
        print(f"ERRO: raiz não encontrada: {raiz}", file=sys.stderr)
        return 1

    print(f"Conferindo a entrega final em {raiz}\n")
    ok_geral = True

    protocolos = [c for c in _md_da_entrega(raiz, "protocolo-avaliacao")
                  if "modelo" not in c.name.lower()]
    protocolo = protocolos[0] if protocolos else None

    ok, mensagem = verificar_protocolo(raiz)
    ok_geral = ok_geral and ok
    print(f"  1. protocolo-avaliacao.md  {'✅' if ok else '❌'}  {mensagem}")

    ok, mensagem = verificar_notebook(raiz)
    ok_geral = ok_geral and ok
    print(f"  2. notebook da comparação {'✅' if ok else '❌'}  {mensagem}")

    ok, mensagem = verificar_acertos(raiz)
    ok_geral = ok_geral and ok
    print(f"  3. acertos.csv            {'✅' if ok else '❌'}  {mensagem}")

    ok, mensagem = verificar_frase(raiz, protocolo)
    ok_geral = ok_geral and ok
    print(f"  4. frase de conclusão     {'✅' if ok else '❌'}  {mensagem}")

    ok, mensagem = rodar_pytest(raiz)
    ok_geral = ok_geral and ok
    print(f"  5. pytest do repositório  {'✅' if ok else '❌'}  {mensagem}")

    if ok_geral:
        print("\nItens de pé e testes verdes.")
        print("Entregue pelo Moodle até a véspera da segunda sexta da "
              "D4, às 23h59.")
        print("A data exata desta turma está na tarefa do Moodle.")
        return 0
    print("\nHá ❌ acima — cada mensagem traz o comando que resolve. "
          "Conserte e rode de novo.")
    return 1


if __name__ == "__main__":
    sys.exit(main())

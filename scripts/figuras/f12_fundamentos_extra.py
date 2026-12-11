"""F12 — Diagramas adicionais do Capítulo 2 e linha do tempo do Capítulo 3.

Gera quatro figuras (as de McNemar e do bootstrap passaram para f13_didaticas.py):
  em_x_ex                 EM e EX em dois casos reais do teste (Seção 2.5.2)
  esquema_x_demonstracoes recuperação de esquema (ilustrativa) e recuperação de exemplos
  selecao_demonstracoes   a mesma pergunta e dois exemplos candidatos: uma mais parecida na pergunta,
                          outra com a mesma estrutura de consulta (Seção 2.5.4)
  linha_do_tempo          trabalhos do Capítulo 3 por ano e por eixo de análise

Uso: python scripts/figuras/f12_fundamentos_extra.py <dir_saida>
     (executar na raiz do repositório: lê resultados/confirmatorio/artifacts/manifest.json)

As perguntas e consultas de `selecao_demonstracoes` são lidas do manifesto: a pergunta de validação
`spider_train_spider_109` (banco bike_1) e os exemplos `spider_train_spider_176` e `..._199` da base.
É o mesmo item da tabela do exemplo do mecanismo (Cap. 4): pela similaridade da pergunta mascarada, a
primeira fica à frente da segunda e entra na seleção de C3; a reordenação estrutural a troca pela segunda (C4).
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import estilo  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402
from diagrama import BORDA, MONO, REALCE, REALCE_AZUL, caixa, eixos, linha, painel, rotulo, seta  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
MANIFESTO = RAIZ / "resultados/confirmatorio/artifacts/manifest.json"
PERGUNTA, DEMO_A, DEMO_B = "spider_train_spider_109", "spider_train_spider_176", "spider_train_spider_199"
# pergunta de teste do banco college_1 (Figura 5 e Quadro do literal traduzido) e uma das demonstrações que C3
# recuperou para ela no teste (registro do teste, campo prompt_demo_ids)
PERGUNTA_C1, DEMO_C1 = "spider_train_spider_3289", "spider_train_spider_3184"


def _sql(s: str) -> str:
    """Espaços múltiplos do Spider reduzidos a um, e quebra antes das cláusulas, só para a leitura na figura."""
    s = " ".join(s.split()).replace(" ,", ",")
    for kw in (" FROM ", " WHERE ", " ORDER BY "):
        s = s.replace(kw, "\n" + kw.strip() + " ")
    s = s.replace(" BETWEEN ", "\n  BETWEEN ")
    linhas = []
    for ln in s.split("\n"):  # lista de colunas longa: uma quebra depois da vírgula
        if len(ln) > 40 and ", " in ln:
            corte = ln.rfind(", ", 0, 40) + 1
            linhas += [ln[:corte], "       " + ln[corte:].strip()]
        else:
            linhas.append(ln)
    return "\n".join(linhas)


def selecao_demonstracoes(saida: Path) -> None:
    man = {e["example_id"]: e for e in json.loads(MANIFESTO.read_text(encoding="utf-8"))["examples"]}
    p, a, b = man[PERGUNTA], man[DEMO_A], man[DEMO_B]
    fig, ax = eixos(estilo.LARGURA, 3.75, ylim=(0, 66))
    aspas = ("“", "”")

    # pergunta de teste
    caixa(ax, 14, 50, 72, 15, "", cor="#ffffff")
    rotulo(ax, 50, 62.6, "Pergunta a responder", fs=7.4, negrito=True, cor=estilo.TINTA)
    rotulo(ax, 50, 58.3, aspas[0] + p["question_pt"] + aspas[1], fs=7.2, cor=estilo.TINTA)
    rotulo(ax, 50, 54.6, "consulta esperada (desconhecida no momento da geração):", fs=6.2, italico=True)
    rotulo(ax, 50, 51.9, " ".join(p["sql"].split()), fs=6.2, mono=True)

    def candidata(x, cor, borda, titulo, d, marca):
        caixa(ax, x, 0, 45, 36, "", cor=cor, borda=borda, lw=1.0)
        rotulo(ax, x + 22.5, 33.4, titulo, fs=7.2, negrito=True, cor=estilo.TINTA)
        q = textwrap.fill(aspas[0] + d["question_pt"] + aspas[1], 46)
        ax.text(x + 2, 30.2, q, ha="left", va="top", fontsize=6.5, color=estilo.TINTA, linespacing=1.25)
        ax.text(x + 2, 22.0, _sql(d["sql"]), ha="left", va="top", fontsize=5.9, family=MONO,
                color=estilo.TINTA, linespacing=1.3)
        ax.text(x + 22.5, 1.4, marca, ha="center", va="bottom", fontsize=6.2, color=estilo.TINTA_2,
                style="italic", linespacing=1.2)

    candidata(0, REALCE_AZUL, estilo.AZUL, "Exemplo A: pergunta mais parecida", a,
              f"palavras em comum ({aspas[0]}data{aspas[1]}, {aspas[0]}temperatura{aspas[1]}),\n"
              "mas outra estrutura: ordenação e limite,\nsem filtro")
    candidata(55, REALCE, estilo.LARANJA, "Exemplo B: mesma estrutura", b,
              "outro assunto (pressão ao nível do mar),\nmas a mesma estrutura: uma tabela\ne um filtro em WHERE")
    seta(ax, 30, 50, 22.5, 36.6, cor=estilo.AZUL)
    seta(ax, 70, 50, 77.5, 36.6, cor=estilo.LARANJA)
    rotulo(ax, 24.0, 44.5, "preferido pela similaridade\nda pergunta mascarada", fs=6.6, ha="right",
           cor=estilo.AZUL)
    rotulo(ax, 76.0, 44.5, "preferido pela similaridade\nestrutural", fs=6.6, ha="left", cor=estilo.LARANJA)
    estilo.salvar(fig, saida, "selecao_demonstracoes")


def esquema_x_demonstracoes(saida: Path) -> None:
    """Recuperação de esquema (ilustrativa) e recuperação de exemplos, com a pergunta do banco college_1."""
    man = {e["example_id"]: e for e in json.loads(MANIFESTO.read_text(encoding="utf-8"))["examples"]}
    p, demo = man[PERGUNTA_C1], man[DEMO_C1]
    aspas = ("\u201c", "\u201d")
    fig, ax = eixos(estilo.LARGURA, 4.0, ylim=(0, 70))
    pergunta = textwrap.fill(aspas[0] + p["question_pt"] + aspas[1], 36)

    def coluna(x0, titulo, indice, item, item_mono, blocos, destaque, rodape, ilustrativo=False, item_texto=""):
        painel(ax, x0, 4.6, 48.5, 64.9, titulo)
        cx = x0 + 24.25
        caixa(ax, x0 + 4, 52, 40.5, 9, pergunta, fs=6.6)
        seta(ax, cx, 52, cx, 48.5)
        caixa(ax, x0 + 4, 41.5, 40.5, 7, indice, cor=estilo.CINZA_MEDIO, fs=6.6)
        seta(ax, cx, 41.5, cx, 38)
        caixa(ax, x0 + 4, 24.2, 40.5, 13.8, "", cor="#ffffff", borda=estilo.LARANJA if destaque else BORDA, lw=1.0)
        ax.text(x0 + 5.5, 36.6, item, ha="left", va="top", fontsize=6.0, color=estilo.TINTA_2, style="italic")
        y_mono = 33.6
        if item_texto:
            ax.text(x0 + 5.5, 33.8, item_texto, ha="left", va="top", fontsize=6.2, color=estilo.TINTA,
                    linespacing=1.2)
            y_mono = 33.8 - 2.3 * (item_texto.count("\n") + 1) - 0.4
        ax.text(x0 + 5.5, y_mono, item_mono, ha="left", va="top", fontsize=5.6, family=MONO, color=estilo.TINTA,
                linespacing=1.25)
        seta(ax, cx, 24.2, cx, 22.4)
        caixa(ax, x0 + 4, 6.2, 40.5, 16.2, "", cor="#ffffff")
        rotulo(ax, cx, 20.5, "Prompt", fs=6.8, negrito=True, cor=estilo.TINTA)
        for i, (t, real) in enumerate(blocos):
            ax.text(x0 + 6, 17.9 - i * 2.5, t, ha="left", va="top", fontsize=6.1,
                    color=estilo.LARANJA if real else estilo.TINTA, fontweight="bold" if real else "normal")
        rotulo(ax, cx, 1.8, rodape, fs=6.6, italico=True, cor=estilo.TINTA)
        if ilustrativo:
            rotulo(ax, x0 + 47, 66.4, "(ilustrativo)", fs=5.8, ha="right", italico=True)

    coluna(0, "(a) Recuperação de esquema", "recuperador sobre um índice\nde tabelas e colunas",
           "item recuperado: parte do esquema",
           "PROFESSOR(EMP_NUM, DEPT_CODE, ...)\nDEPARTMENT(DEPT_CODE, DEPT_NAME, ...)",
           [("1. Instrução", False), ("2. Esquema reduzido às tabelas recuperadas", True), ("3. Pergunta", False)],
           True, "informa ao modelo sobre o que consultar", ilustrativo=True)
    sql = " ".join(demo["sql"].split()).replace(" WHERE ", "\nWHERE ")
    coluna(51.5, "(b) Recuperação de exemplos", "recuperador sobre um índice\nde pares pergunta\u2013SQL",
           "item recuperado: um par pergunta\u2013consulta",
           sql,
           [("1. Instrução", False), ("2. Esquema completo", False), ("3. Exemplos recuperados", True),
            ("4. Pergunta", False)],
           True, "informa ao modelo como consultar (objeto deste trabalho)",
           item_texto=textwrap.fill(aspas[0] + demo["question_pt"] + aspas[1], 50))
    estilo.salvar(fig, saida, "esquema_x_demonstracoes")


REGISTRO_TESTE = RAIZ / "resultados/confirmatorio/artifacts/runs-v2/confirmatorio-test-a99f7394fedc945b-fb350ed2.jsonl"
# dois casos reais do teste em Português: uma predição equivalente escrita de outro modo (EM recusa, EX aceita) e um
# falso positivo da EX (colunas erradas, mas as duas consultas devolvem resultado vazio neste banco)
CASO_EQUIV = ("spider_train_spider_4214", "C2")
CASO_FALSO = ("spider_train_spider_3430", "C0")


def em_x_ex(saida: Path) -> None:
    alvo = {CASO_EQUIV, CASO_FALSO}
    regs = {}
    with REGISTRO_TESTE.open(encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            if r["lang"] == "pt" and (r["example_id"], r["condition"]) in alvo:
                regs[(r["example_id"], r["condition"])] = r
    eq, fp = regs[CASO_EQUIV], regs[CASO_FALSO]
    assert eq["ex_correct"] and not eq["em_oficial"] and not eq["ex_ambos_vazios"]
    assert fp["ex_correct"] and not fp["em_oficial"] and fp["ex_ambos_vazios"]
    fig, ax = eixos(estilo.LARGURA, 3.6, ylim=(0, 64))
    aspas = ("“", "”")

    def quebra_sql(s: str) -> str:
        import re
        s = " ".join(s.split()).replace(" ,", ",")
        for kw in (" FROM ", " JOIN ", " ON ", " WHERE "):
            s = s.replace(kw, "\n  " + kw.strip() + " ")
        # AND só quebra quando não fecha um BETWEEN
        s = re.sub(r"(?<!BETWEEN '\d{4}-\d{2}-\d{2}') AND ", "\n  AND ", s)
        return s.replace(" BETWEEN ", "\n    BETWEEN ")

    def painel_caso(x0, titulo, r, veredito_em, veredito_ex, obs):
        painel(ax, x0, 0, 48.5, 63.5, titulo)
        ax.text(x0 + 2, 57.2, textwrap.fill(aspas[0] + r["question_raw"] + aspas[1], 50), ha="left", va="top",
                fontsize=6.4, color=estilo.TINTA, style="italic", linespacing=1.2)
        for y, rot, sql, cor in ((46.5, "Referência", r["gold_sql"], "#ffffff"),
                                 (28.5, "Predição", r["generated_sql"], "#ffffff")):
            caixa(ax, x0 + 2, y - 15.5, 44.5, 16.5, "", cor=cor)
            ax.text(x0 + 3.2, y - 0.4, rot, ha="left", va="top", fontsize=6.4, fontweight="bold",
                    color=estilo.TINTA_2)
            ax.text(x0 + 3.2, y - 3.3, quebra_sql(sql), ha="left", va="top", fontsize=5.2, family=MONO,
                    color=estilo.TINTA, linespacing=1.25)
        for i, (metrica, ok) in enumerate((("EM", veredito_em), ("EX", veredito_ex))):
            cx = x0 + 2 + i * 22.5
            caixa(ax, cx, 5.5, 21.5, 5.6, f"{metrica}: {'correta' if ok else 'incorreta'}", fs=6.8, negrito=True,
                  cor=REALCE_AZUL if ok else REALCE, borda=estilo.AZUL if ok else estilo.LARANJA, lw=1.0)
        rotulo(ax, x0 + 24.25, 2.6, obs, fs=6.0, italico=True)

    painel_caso(0, "(a) Equivalente, escrita de outro modo", eq, False, True,
                f"mesmo resultado ({eq['ex_linhas_ref']} linhas): EM recusa consulta correta")
    painel_caso(51.5, "(b) Errada, mas com o mesmo resultado", fp, False, True,
                "coluna errada; as duas devolvem resultado vazio")
    estilo.salvar(fig, saida, "em_x_ex")


TRABALHOS = [  # (ano, eixo, nome, descrição curta) — eixos como no Capítulo 3; a ordem define o empilhamento
    (2023, 0, "Chang e Fosler-\nLussier (2023a)", "exemplos do banco\nno prompt"),
    (2023, 0, "ODIS (Chang e Fosler-\nLussier, 2023b)", "a distribuição das\nconsultas SQL importa"),
    (2024, 0, "LPE-SQL", "base de exemplos\nque cresce"),
    (2023, 1, "ReFSQL", "estrutura, com\nrecuperador treinado"),
    (2024, 1, "DAIL-SQL", "pergunta mascarada\n+ SQL preliminar"),
    (2024, 1, "ASTReS", "reordenação pela\nárvore sintática"),
    (2024, 1, "Solid-SQL", "esqueleto da pergunta\ne da consulta"),
    (2024, 1, "Dubo-SQL", "pergunta, com\ndiversidade"),
    (2025, 1, "OpenSearch-SQL", "pergunta\nmascarada"),
    (2024, 2, "Ziletti et al.", "saúde: entidades\nmascaradas"),
    (2025, 2, "Carvalho et al.;\nPedroso et al.", "Português × Inglês,\nsem exemplos"),
    (2026, 2, "Bouattour et al.", "banco industrial;\ncusto dos exemplos"),
    (2026, 2, "Nobre et al.", "BIRD em Português;\nefeito do raciocínio"),
]
EIXOS = ("Por que os\nexemplos\najudam", "Critérios de\nseleção", "Condições\nrealistas e\noutros idiomas")


def linha_do_tempo(saida: Path) -> None:
    fig, ax = eixos(estilo.LARGURA, 5.1, xlim=(0, 100), ylim=(12, 101))
    anos = (2023, 2024, 2025, 2026)
    x_ano = {a: 28 + i * 20.5 for i, a in enumerate(anos)}
    faixas = {0: (72.5, 96.5), 1: (35.5, 70.5), 2: (14, 33.5)}
    larg, folga = 19.0, 1.2

    def altura(nome: str, desc: str) -> float:
        return 1.7 + 2.45 * (nome.count("\n") + 1) + 2.1 * (desc.count("\n") + 1)

    for e, (y_inf, y_sup) in faixas.items():
        ax.add_patch(FancyBboxPatch((0, y_inf), 100, y_sup - y_inf, boxstyle="round,pad=0,rounding_size=1.2",
                                    facecolor=estilo.CINZA_CLARO, edgecolor="none", zorder=0))
        rotulo(ax, 1.4, (y_inf + y_sup) / 2, EIXOS[e], fs=6.8, ha="left", negrito=True, cor=estilo.TINTA_2)
    for a, x in x_ano.items():
        rotulo(ax, x, 99.6, str(a), fs=7.8, negrito=True, cor=estilo.TINTA)
        linha(ax, [x, x], [14, 97.6], cor=estilo.GRADE, lw=0.6)

    def cartao(cx, topo, nome, desc, cor="#ffffff", borda=BORDA, lw=0.7):
        h = altura(nome, desc)
        caixa(ax, cx - larg / 2, topo - h, larg, h, cor=cor, borda=borda, lw=lw, raio=0.8, z=2)
        ax.text(cx, topo - 1.0, nome, ha="center", va="top", fontsize=6.1, fontweight="bold", color=estilo.TINTA,
                linespacing=1.1, zorder=3)
        ax.text(cx, topo - h + 0.9, desc, ha="center", va="bottom", fontsize=5.5, color=estilo.TINTA_2,
                linespacing=1.1, zorder=3)
        return h

    por_celula: dict[tuple[int, int], list] = {}
    for t in TRABALHOS:
        por_celula.setdefault((t[0], t[1]), []).append(t)
    for (ano, eixo), lista in por_celula.items():
        y_inf, y_sup = faixas[eixo]
        alturas = [altura(t[2], t[3]) for t in lista]
        total = sum(alturas) + folga * (len(lista) - 1)
        topo = (y_inf + y_sup) / 2 + total / 2
        for t, h in zip(lista, alturas):
            cartao(x_ano[ano], topo, t[2], t[3])
            topo -= h + folga
    # este trabalho
    yc = (faixas[1][0] + faixas[1][1]) / 2
    cartao(x_ano[2026], yc + 6.0, "Este trabalho", "pergunta, pergunta\nmascarada e\nreordenação estrutural,\n"
           "em Português e Inglês", cor=REALCE, borda=estilo.LARANJA, lw=1.1)
    estilo.salvar(fig, saida, "linha_do_tempo")


def main(saida: Path) -> None:
    estilo.aplicar()
    esquema_x_demonstracoes(saida)
    em_x_ex(saida)
    selecao_demonstracoes(saida)
    linha_do_tempo(saida)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

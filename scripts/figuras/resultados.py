"""Figuras dos resultados, a partir do JSON de `tcc-rag analise`.

Gera:
  acuracia_estrategias   acurácia de execução de cada estratégia, em Português e Inglês, com IC de 95% (Wilson)
  acuracia_dificuldade   acurácia em Português por nível de dificuldade, para as cinco estratégias
  efeitos_pareados       diferenças pareadas e diferença entre os ganhos nos dois idiomas, com IC de 95%
  acuracia_custo         acurácia × tokens de entrada e latência por pergunta
  acerto_estrutural_h3   acurácia com e sem acerto estrutural
  literal_idiomas        acurácia por estratégia e idioma, com e sem valor traduzido

Uso: python scripts/figuras/resultados.py <analise-<split>-<hash>.json> <dir_saida> [sufixo]

Nenhum número é digitado aqui: tudo vem do arquivo de análise. As estratégias aparecem pelo nome
(`estilo.NOME_CONDICAO` e `estilo.NOME_CURTO`); os códigos C0–C4 são só as chaves do arquivo.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import estilo  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

CONDS = ("C0", "C1", "C2", "C3", "C4")


def _sinal(v: float) -> str:
    return ("+" if v >= 0 else "−") + estilo.pct(abs(v))


def _wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (centro - meia), 100 * (centro + meia)


def _cabecalho_linha(ax, y: float, nome: str, desc: str) -> None:
    """Título de uma linha do gráfico, alinhado à esquerda do eixo: o nome em preto e, ao lado, em cinza, o
    que ele compara."""
    trans = ax.get_yaxis_transform()
    fundo = dict(facecolor=estilo.SUPERFICIE, edgecolor="none", pad=1.0)  # cobre a grade sob o texto
    t = ax.text(0.0, y, nome, transform=trans, ha="left", va="center", fontsize=8, color=estilo.TINTA,
                fontweight="bold", bbox=fundo, zorder=5)
    if desc:
        ax.annotate(desc, xy=(1, 0.5), xycoords=t, xytext=(5, 0), textcoords="offset points", ha="left",
                    va="center", fontsize=7.4, color=estilo.TINTA_2, bbox=fundo, zorder=5)


def f06_efeitos(a: dict, saida: Path, sufixo: str) -> None:
    """Diferenças pareadas de acurácia de execução, com IC de 95%.

    Cada linha tem um título (o nome da diferença e as estratégias subtraídas) e, abaixo, o ponto e o intervalo
    em Português e em Inglês; à direita, os valores."""
    linhas = [  # (chave, nome, primeira − segunda)
        ("C3-C2", "Efeito do mascaramento (comparação principal)", "pergunta mascarada − pela pergunta"),
        ("C4-C2", "H1", "reordenação estrutural − pela pergunta"),
        ("C4-C3", "Efeito da reordenação", "reordenação estrutural − pergunta mascarada"),
        ("C2-C1", "Efeito da recuperação", "pela pergunta − exemplos fixos"),
        ("C1-C0", "Efeito dos exemplos fixos", "exemplos fixos − sem exemplos"),
    ]
    did = a.get("diferencas_em_diferencas") or {}  # diferença entre os ganhos sobre a estratégia sem exemplos
    extras = [(k, r1, r2) for k, r1, r2 in (
        ("h2_original_c4_c0", "Δ: reordenação estrutural × sem exemplos (H2)",
         "ganho em Português − ganho em Inglês"),
        ("exploratoria_c3_c0", "Δ: pergunta mascarada × sem exemplos", "exploratória"),
    ) if k in did]
    n_linhas = len(linhas) + len(extras)
    fig, ax = plt.subplots(figsize=(estilo.LARGURA, 0.56 * n_linhas + 1.0))
    passo = 1.0
    y = 0.0
    lim = 1.0
    linhas_y = []  # (y do título, y dos pontos PT, EN)
    for chave, nome, desc in linhas:
        y_pt, y_en = y - 0.30, y - 0.58
        for lang, yy, cor, marc, cheio in (("pt", y_pt, estilo.AZUL, "o", True),
                                           ("en", y_en, estilo.LARANJA, "s", False)):
            c = a["contrastes"].get(f"{chave}|{lang}")
            if not c:
                continue
            lo, hi = c["ic95"]
            lim = max(lim, abs(lo), abs(hi))
            ax.plot([lo, hi], [yy, yy], color=cor, linewidth=1.6, solid_capstyle="round", zorder=2)
            ax.plot([c["diferenca_pp"]], [yy], marker=marc, markersize=6.0, color=cor,
                    markerfacecolor=cor if cheio else "#ffffff", markeredgewidth=1.4, zorder=3, linestyle="none")
        linhas_y.append((chave, nome, desc, y, y_pt, y_en))
        y -= passo
    extras_y = []
    if extras:
        y -= 0.25
        for chave, nome, desc in extras:
            d = did[chave]
            yy = y - 0.36
            lim = max(lim, abs(d["low"]), abs(d["high"]))
            ax.plot([d["low"], d["high"]], [yy, yy], color=estilo.TINTA_2, linewidth=1.6, solid_capstyle="round",
                    zorder=2)
            ax.plot([d["delta_pp"]], [yy], marker="D", markersize=5.5, color=estilo.TINTA_2, zorder=3,
                    linestyle="none")
            extras_y.append((chave, nome, desc, y, yy))
            y -= 0.78
    lim = math.ceil(lim / 2.0) * 2.0 + 1
    ax.axvline(0, color=estilo.TINTA_3, linewidth=0.8, zorder=1)
    ax.set_xlim(-lim, lim * 1.75)
    x_txt = lim * 1.08
    for chave, nome, desc, yt, y_pt, y_en in linhas_y:
        _cabecalho_linha(ax, yt, nome, desc)
        for lang, yy in (("pt", y_pt), ("en", y_en)):
            c = a["contrastes"].get(f"{chave}|{lang}")
            if c:
                ax.text(x_txt, yy, f"{lang.upper()}  {_sinal(c['diferenca_pp'])}  "
                        f"[{_sinal(c['ic95'][0])}; {_sinal(c['ic95'][1])}]", ha="left", va="center", fontsize=7.6,
                        color=estilo.TINTA)
    for chave, nome, desc, yt, yy in extras_y:
        _cabecalho_linha(ax, yt, nome, desc)
        d = did[chave]
        ax.text(x_txt, yy, f"Δ  {_sinal(d['delta_pp'])}  [{_sinal(d['low'])}; {_sinal(d['high'])}]", ha="left",
                va="center", fontsize=7.6, color=estilo.TINTA)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(y + 0.15, 0.35)
    passo_x = 2 if lim <= 9 else 5
    maximo = int(lim // passo_x) * passo_x
    ticks = list(range(-maximo, maximo + 1, passo_x))
    ax.set_xticks(ticks)
    ax.set_xticklabels([("+" if t > 0 else "−" if t < 0 else "") + str(abs(t)) for t in ticks])
    ax.set_xlabel("Diferença de acurácia de execução (pontos percentuais) e IC de 95%", loc="left")
    ax.xaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    marcas = [
        plt.Line2D([], [], color=estilo.AZUL, marker="o", markersize=6, linewidth=1.6, label="Português Brasileiro"),
        plt.Line2D([], [], color=estilo.LARANJA, marker="s", markersize=6, markerfacecolor="#ffffff",
                   markeredgewidth=1.4, linewidth=1.6, label="Inglês"),
    ]
    if extras:
        marcas.append(plt.Line2D([], [], color=estilo.TINTA_2, marker="D", markersize=5.5, linewidth=1.6,
                                 label="Diferença entre os ganhos (PT − EN)"))
    ax.legend(handles=marcas, ncol=len(marcas), loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False,
              columnspacing=1.6, handlelength=1.8, borderaxespad=0.2)
    fig.subplots_adjust(left=0.02, right=0.98)
    estilo.salvar(fig, saida, f"efeitos_pareados{sufixo}")


def f07_custo(a: dict, saida: Path, sufixo: str) -> None:
    """Acurácia × tokens de entrada (PT) e latência por pergunta, por estratégia."""
    lat = (a.get("custo") or {}).get("latencia") or {}
    tem_lat = any(f"{c}|pt" in lat for c in CONDS)
    # com a latência, os dois painéis ficam um sobre o outro, para caber o nome das estratégias
    fig, eixos = plt.subplots(2 if tem_lat else 1, 1, figsize=(estilo.LARGURA, 5.0 if tem_lat else 2.9),
                              gridspec_kw={"height_ratios": [1.4, 1]} if tem_lat else None)
    ax = eixos[0] if tem_lat else eixos
    xs, ys = [], []
    brutos = {c: a["celulas"][f"{c}|pt"]["prompt_tokens_total_medio"] for c in CONDS if f"{c}|pt" in a["celulas"]}
    largura_x = (max(brutos.values()) - min(brutos.values())) or 1
    # estratégias com praticamente o mesmo custo são afastadas na horizontal só o
    # bastante para os intervalos não se sobreporem; o rótulo traz o valor exato
    desvio = {c: 0.0 for c in brutos}
    ordenadas = sorted(brutos, key=brutos.get)
    for i, j in zip(ordenadas, ordenadas[1:]):
        if brutos[j] - brutos[i] < 0.03 * largura_x:
            desvio[i] -= 0.012 * largura_x
            desvio[j] += 0.012 * largura_x
    for c in CONDS:
        cel = a["celulas"].get(f"{c}|pt")
        if not cel:
            continue
        x, y = cel["prompt_tokens_total_medio"] + desvio[c], 100 * cel["ex"]
        lo, hi = _wilson(cel["acertos"], cel["n"])
        ax.plot([x, x], [lo, hi], color=estilo.COR_CONDICAO[c], linewidth=1.2, zorder=2)
        ax.plot([x], [y], marker=estilo.MARCADOR[c], markersize=7.5, color=estilo.COR_CONDICAO[c],
                markeredgecolor="#ffffff", markeredgewidth=1.0, zorder=3, linestyle="none")
        xs.append(x)
        ys.append((lo, y, hi))
    # rótulos diretos com o valor (a estratégia é identificada pela legenda: cor e marcador), afastando os que
    # colidem
    usados: list[tuple[float, float]] = []
    span_x = max(xs) - min(xs) or 1
    largura_rotulo = 0.10 * span_x  # largura aproximada do texto, em unidades do eixo
    a_esquerda = False
    # do maior valor para o menor, para que a ordem vertical dos rótulos siga a dos pontos
    for c in sorted((c for c in CONDS if f"{c}|pt" in a["celulas"]), key=lambda c: -a["celulas"][f"{c}|pt"]["ex"]):
        cel = a["celulas"].get(f"{c}|pt")
        x, y = cel["prompt_tokens_total_medio"] + desvio[c], 100 * cel["ex"]
        dx, ha = 0.035 * span_x, "left"
        yy = y
        while any(abs(x - ux) < 0.22 * span_x and abs(yy - uy) < 1.3 for ux, uy in usados):
            yy -= 1.3
        usados.append((x, yy))
        # se o rótulo, à direita, atravessaria o intervalo de outra estratégia e à esquerda não,
        # ele vai para a esquerda
        def atravessa(x0: float, x1: float) -> bool:
            return any(x0 < xo < x1 and lo - 0.6 <= yy <= hi + 0.6 for xo, (lo, _, hi) in zip(xs, ys) if xo != x)

        if atravessa(x, x + dx + largura_rotulo) and not atravessa(x - dx - largura_rotulo, x):
            dx, ha = -dx, "right"
            a_esquerda = True
        ax.text(x + dx, yy, f"{estilo.pct(y)}%", ha=ha, va="center", fontsize=8, color=estilo.TINTA)
    ax.set_xlabel("Tokens de entrada por pergunta (média)")
    ax.set_ylabel("Acurácia de execução (%)")
    ax.set_xlim(min(xs) - (0.25 if a_esquerda else 0.12) * span_x, max(xs) + 0.20 * span_x)
    lo_all, hi_all = min(v[0] for v in ys), max(v[2] for v in ys)
    ax.set_ylim(math.floor(lo_all / 5) * 5 - 1, math.ceil(hi_all / 5) * 5 + 1)
    ax.yaxis.set_major_locator(plt.MultipleLocator(5))
    ax.yaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    marcas = [plt.Line2D([], [], color=estilo.COR_CONDICAO[c], marker=estilo.MARCADOR[c], markersize=7,
                         markeredgecolor="#ffffff", linestyle="none", label=estilo.NOME_CURTO[c])
              for c in CONDS if f"{c}|pt" in a["celulas"]]
    ax.legend(handles=marcas, ncol=len(marcas), loc="lower left", bbox_to_anchor=(-0.09, 1.0 if not tem_lat else 1.09),
              frameon=False, columnspacing=0.9, handletextpad=0.1, borderaxespad=0.2, fontsize=7.6)
    if tem_lat:
        ax.set_title("(a) Acurácia e tokens de entrada", loc="left", color=estilo.TINTA_2)

    if tem_lat:
        bx = eixos[1]
        nomes = [c for c in CONDS if f"{c}|pt" in lat]
        for i, c in enumerate(nomes):
            v = lat[f"{c}|pt"]
            p50, p95 = v["total_ms_p50"] / 1000, v["total_ms_p95"] / 1000
            bx.plot([p50, p95], [i, i], color=estilo.COR_CONDICAO[c], linewidth=1.6, solid_capstyle="round", zorder=2)
            bx.plot([p50], [i], marker=estilo.MARCADOR[c], markersize=7.5, color=estilo.COR_CONDICAO[c],
                    markeredgecolor="#ffffff", markeredgewidth=1.0, zorder=3, linestyle="none")
            bx.plot([p95], [i], marker="|", markersize=8, color=estilo.COR_CONDICAO[c], zorder=3, linestyle="none")
            bx.text(p95 + 0.02 * max(lat[f"{k}|pt"]["total_ms_p95"] for k in nomes) / 1000, i,
                    f"{estilo.pct(p50)} s", ha="left", va="center", fontsize=8)
        bx.set_yticks(range(len(nomes)))
        bx.set_yticklabels([estilo.NOME_CURTO[c] for c in nomes])
        bx.invert_yaxis()
        bx.set_xlim(0, 1.22 * max(lat[f"{k}|pt"]["total_ms_p95"] for k in nomes) / 1000)
        bx.set_xlabel("Segundos por pergunta (mediana e percentil 95)")
        bx.xaxis.grid(True, zorder=0)
        bx.set_axisbelow(True)
        bx.tick_params(axis="y", length=0)
        bx.set_title("(b) Latência fim a fim", loc="left", color=estilo.TINTA_2)
    fig.tight_layout(h_pad=1.4)
    estilo.salvar(fig, saida, f"acuracia_custo{sufixo}")


def f08_h3(a: dict, saida: Path, sufixo: str) -> None:
    """Acurácia com e sem acerto estrutural, por estratégia (PT)."""
    conds = [c for c in ("C1", "C2", "C3", "C4") if f"{c}|pt" in a["h3"]]
    fig, ax = plt.subplots(figsize=(estilo.LARGURA, 0.75 * len(conds) + 1.2))
    for i, c in enumerate(conds):
        h = a["h3"][f"{c}|pt"]
        t = h["tabela"]
        n_com, n_sem = t["hit_correta"] + t["hit_incorreta"], t["sem_hit_correta"] + t["sem_hit_incorreta"]
        com = 100 * h["ex_com_acerto_estrutural"] if h["ex_com_acerto_estrutural"] is not None else None
        sem = 100 * h["ex_sem_acerto_estrutural"] if h["ex_sem_acerto_estrutural"] is not None else None
        if com is not None and sem is not None:
            ax.plot([sem, com], [i, i], color=estilo.CINZA_MEDIO, linewidth=2.2, zorder=1, solid_capstyle="round")
        if sem is not None:
            ax.plot([sem], [i], marker="o", markersize=7.5, markerfacecolor="#ffffff", markeredgecolor=estilo.TINTA_2,
                    markeredgewidth=1.5, zorder=3, linestyle="none")
        if com is not None:
            ax.plot([com], [i], marker="o", markersize=7.5, color=estilo.AZUL, markeredgecolor="#ffffff",
                    markeredgewidth=1.0, zorder=3, linestyle="none")
        ic, ica = h.get("ic95"), h.get("ic95_ajustada")
        bruta = (f"bruta: {_sinal(h['diferenca_pp'])}  [{_sinal(ic[0])}; {_sinal(ic[1])}]"
                 if h.get("diferenca_pp") is not None and ic else "bruta: —")
        aj = h.get("diferenca_ajustada_dificuldade_pp")
        ajust = (f"ajustada: {_sinal(aj)}  [{_sinal(ica[0])}; {_sinal(ica[1])}]" if aj is not None and ica
                 else "ajustada: —")
        ax.text(91.5, i, f"{bruta}\n{ajust}\ncom: n = {n_com} · sem: n = {n_sem}", ha="left", va="center",
                fontsize=7.2, linespacing=1.35)
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([estilo.NOME_CURTO[c] for c in conds])
    ax.invert_yaxis()
    ax.set_ylim(len(conds) - 0.5, -0.5)
    ax.set_xlim(55, 90)
    ax.set_xticks([55, 60, 65, 70, 75, 80, 85, 90])
    ax.set_xlabel("Acurácia de execução (%)", loc="left")
    ax.xaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    marcas = [
        plt.Line2D([], [], color=estilo.AZUL, marker="o", markersize=7, linestyle="none",
                   label="Com acerto estrutural"),
        plt.Line2D([], [], markerfacecolor="#ffffff", markeredgecolor=estilo.TINTA_2, markeredgewidth=1.5, marker="o",
                   markersize=7, linestyle="none", label="Sem acerto estrutural"),
    ]
    ax.legend(handles=marcas, ncol=2, loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False,
              columnspacing=1.6, borderaxespad=0.2, handletextpad=0.3)
    ax.text(91.5, -0.95, "Diferença (pp) e IC de 95%", ha="left", va="center", fontsize=7.6, color=estilo.TINTA_2,
            fontweight="bold")
    fig.subplots_adjust(right=0.60)
    estilo.salvar(fig, saida, f"acerto_estrutural_h3{sufixo}")


def f11_literal(a: dict, saida: Path, sufixo: str) -> None:
    """Acurácia por estratégia e idioma com e sem valor traduzido (estratos LT e SL da análise)."""
    lt = a.get("literal_traduzido")
    if not lt:
        return
    estratos = [(e, lt["por_estrato"][e]) for e in ("LT", "SL") if lt["por_estrato"].get(e)]
    titulos = {"LT": "Com valor traduzido", "SL": "Sem valor traduzido"}
    fig, eixos_ = plt.subplots(1, len(estratos), figsize=(estilo.LARGURA, 2.7), sharey=True)
    xs = list(range(len(CONDS)))
    for ax, (e, b) in zip(eixos_, estratos):
        pt = [100 * b["ex"][f"{c}|pt"] for c in CONDS]
        en = [100 * b["ex"][f"{c}|en"] for c in CONDS]
        ax.fill_between(xs, pt, en, color=estilo.CINZA_CLARO, zorder=0, linewidth=0)
        ax.plot(xs, en, color=estilo.LARANJA, marker="s", markersize=4.5, linewidth=1.3, label="Inglês", zorder=3)
        ax.plot(xs, pt, color=estilo.AZUL, marker="o", markersize=4.5, linewidth=1.3, label="Português", zorder=3)
        for x, (vp, ve) in enumerate(zip(pt, en)):
            ax.text(x, ve + 2.2, estilo.pct(ve), ha="center", va="bottom", fontsize=6.6, color=estilo.LARANJA)
            ax.text(x, vp - 2.2, estilo.pct(vp), ha="center", va="top", fontsize=6.6, color=estilo.AZUL)
        ax.set_xticks(xs, [estilo.NOME_CURTO[c].replace(" ", "\n", 1) for c in CONDS], fontsize=7,
                      linespacing=1.1)
        ax.set_title(f"{titulos[e]} ($n$ = {b['n']})", loc="left", fontsize=8.6, color=estilo.TINTA)
        ax.set_ylim(20, 95)
        ax.grid(axis="y", color=estilo.GRADE, linewidth=0.5)
        ax.set_axisbelow(True)
    eixos_[0].set_ylabel("Acurácia de execução (%)")
    eixos_[0].legend(loc="lower right", frameon=False, handlelength=1.6)
    fig.tight_layout(w_pad=1.5)
    estilo.salvar(fig, saida, f"literal_idiomas{sufixo}")


def acuracia_estrategias(a: dict, saida: Path, sufixo: str) -> None:
    """Acurácia de execução de cada estratégia em Português e em Inglês, com o IC de 95% de cada proporção.

    O arquivo de análise não guarda intervalos por proporção (os do bootstrap são de diferenças), então o
    intervalo é o de Wilson, calculado das contagens de acertos (`acertos` e `n` de cada célula)."""
    conds = [c for c in CONDS if f"{c}|pt" in a["celulas"]]
    fig, ax = plt.subplots(figsize=(estilo.LARGURA, 0.5 * len(conds) + 0.95))
    langs = (("pt", -0.13, estilo.AZUL, "o", True, "Português Brasileiro"),
             ("en", 0.13, estilo.LARANJA, "s", False, "Inglês"))
    los, his = [], []
    for i, c in enumerate(conds):
        for lang, dy, cor, marc, cheio, _ in langs:
            cel = a["celulas"].get(f"{c}|{lang}")
            if not cel:
                continue
            lo, hi = _wilson(cel["acertos"], cel["n"])
            los.append(lo)
            his.append(hi)
            ax.plot([lo, hi], [i + dy, i + dy], color=cor, linewidth=1.6, solid_capstyle="round", zorder=2)
            ax.plot([100 * cel["ex"]], [i + dy], marker=marc, markersize=6.0, color=cor,
                    markerfacecolor=cor if cheio else "#ffffff", markeredgewidth=1.4, zorder=3, linestyle="none")
    x0 = math.floor(min(los) / 5) * 5
    x1 = math.ceil(max(his) / 5) * 5
    ax.set_xlim(x0, x1 + 0.62 * (x1 - x0))
    x_txt = x1 + 0.04 * (x1 - x0)
    for i, c in enumerate(conds):
        for lang, dy, *_ in langs:
            cel = a["celulas"].get(f"{c}|{lang}")
            if not cel:
                continue
            lo, hi = _wilson(cel["acertos"], cel["n"])
            ax.text(x_txt, i + dy, f"{lang.upper()}  {estilo.pct(100 * cel['ex'])}  "
                    f"[{estilo.pct(lo)}; {estilo.pct(hi)}]", ha="left", va="center", fontsize=7.6)
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([estilo.NOME_CONDICAO[c] for c in conds])
    ax.invert_yaxis()
    ax.set_ylim(len(conds) - 0.5, -0.5)
    ax.set_xticks(range(x0, x1 + 1, 5))
    ax.spines["bottom"].set_bounds(x0, x1)
    ax.set_xlabel("Acurácia de execução (%) e IC de 95%", loc="left")
    ax.xaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    marcas = [plt.Line2D([], [], color=cor, marker=marc, markersize=6, linewidth=1.6,
                         markerfacecolor=cor if cheio else "#ffffff", markeredgewidth=1.4, label=rot)
              for _, _, cor, marc, cheio, rot in langs]
    ax.legend(handles=marcas, ncol=2, loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False,
              columnspacing=1.6, handlelength=1.8, borderaxespad=0.2)
    fig.subplots_adjust(left=0.33, right=0.99)
    estilo.salvar(fig, saida, f"acuracia_estrategias{sufixo}")


def acuracia_dificuldade(a: dict, saida: Path, sufixo: str) -> None:
    """Acurácia em Português por nível de dificuldade (os mesmos dados da tabela teste_dificuldade)."""
    niveis = (("easy", "Fácil"), ("medium", "Médio"), ("hard", "Difícil"), ("extra", "Extra"))
    conds = [c for c in CONDS if f"{c}|pt" in a["celulas"]]
    fig, ax = plt.subplots(figsize=(estilo.LARGURA, 3.0))
    larg = 0.16
    vals = []
    for j, c in enumerate(conds):
        d = a["celulas"][f"{c}|pt"]["por_dificuldade"]
        xs = [i + (j - (len(conds) - 1) / 2) * larg for i in range(len(niveis))]
        ys = [100 * d[k]["ex"] for k, _ in niveis]
        vals += ys
        ax.plot(xs, ys, linestyle="none", marker=estilo.MARCADOR[c], markersize=6.5, color=estilo.COR_CONDICAO[c],
                markeredgecolor="#ffffff", markeredgewidth=0.8, zorder=3, label=estilo.NOME_CURTO[c])
        for x, y in zip(xs, ys):
            ax.text(x, y + 1.4, estilo.pct(y), ha="center", va="bottom", fontsize=6.4, color=estilo.TINTA)
    n = a["celulas"][f"{conds[0]}|pt"]["por_dificuldade"]
    ax.set_xticks(range(len(niveis)))
    ax.set_xticklabels([f"{rot}\n($n$ = {n[k]['n']})" for k, rot in niveis], linespacing=1.3)
    ax.set_xlim(-0.55, len(niveis) - 0.45)
    y0 = math.floor((min(vals) - 6) / 10) * 10
    ax.set_ylim(y0, math.ceil((max(vals) + 6) / 10) * 10)
    ax.yaxis.set_major_locator(plt.MultipleLocator(10))
    ax.set_ylabel("Acurácia de execução (%)")
    ax.yaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=0)
    ax.legend(ncol=len(conds), loc="lower left", bbox_to_anchor=(-0.08, 1.0), frameon=False, columnspacing=0.9,
              handletextpad=0.1, borderaxespad=0.2, fontsize=7.6)
    fig.subplots_adjust(left=0.08, right=0.99)
    estilo.salvar(fig, saida, f"acuracia_dificuldade{sufixo}")


def main(entrada: Path, saida: Path, sufixo: str = "") -> None:
    a = json.loads(entrada.read_text(encoding="utf-8"))
    estilo.aplicar()
    acuracia_estrategias(a, saida, sufixo)
    acuracia_dificuldade(a, saida, sufixo)
    f06_efeitos(a, saida, sufixo)
    f07_custo(a, saida, sufixo)
    f08_h3(a, saida, sufixo)
    f11_literal(a, saida, sufixo)
    print("figuras em", saida)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "")

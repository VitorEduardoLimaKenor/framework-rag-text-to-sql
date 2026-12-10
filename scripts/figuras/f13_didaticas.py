"""F13 — Figuras didáticas do Capítulo 2 (esquemas, sem dados do experimento).

Gera três figuras:
  transformer_decodificador  um Transformer só com decodificador, como o modelo usado no trabalho, lido da
                             esquerda para a direita: do prompt em tokens à probabilidade do próximo token
                             (adaptado de Vaswani et al., 2017, Figura 1, lado direito)
  mcnemar                    a tabela de pares do teste de McNemar
  bootstrap                  o sorteio com reposição e o intervalo de confiança dele obtido

Uso: python scripts/figuras/f13_didaticas.py <dir_saida>
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import estilo  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from diagrama import BORDA, REALCE, REALCE_AZUL, caixa, eixos, linha, painel, rotulo, seta  # noqa: E402


def transformer_decodificador(saida: Path) -> None:
    fig, ax = eixos(estilo.LARGURA, 3.0, ylim=(-2, 50))
    yc, hc = 14, 22  # faixa central das caixas
    meio = yc + hc / 2

    # 1. prompt em tokens
    rotulo(ax, 8.5, 45.5, "1. Prompt", fs=8.4, negrito=True, cor=estilo.TINTA)
    partes = ("instrução", "esquema", "exemplos", "pergunta")
    for i, p in enumerate(partes):
        caixa(ax, 1, yc + hc - 5.2 - i * 5.6, 15, 4.6, p, fs=7.2, cor=REALCE if p == "exemplos" else "#ffffff",
              borda=estilo.LARANJA if p == "exemplos" else BORDA, lw=1.0 if p == "exemplos" else 0.7)

    # 2. embedding + posição
    seta(ax, 16.5, meio, 20, meio)
    rotulo(ax, 27.5, 45.5, "2. Vetores", fs=8.4, negrito=True, cor=estilo.TINTA)
    caixa(ax, 20, yc + 3, 15, hc - 6, "embedding\nde cada token\n+\nposição", fs=7.5, cor=estilo.CINZA_CLARO)

    # 3. bloco repetido
    seta(ax, 35.5, meio, 39, meio)
    rotulo(ax, 55.5, 45.5, "3. Bloco repetido muitas vezes", fs=8.4, negrito=True, cor=estilo.TINTA)
    painel(ax, 39, yc - 4, 33, hc + 8, cor=estilo.CINZA_CLARO)
    caixa(ax, 40.5, yc + 4, 14.5, hc - 8, "autoatenção\n(cada token\nconsulta os\nanteriores)", fs=7.1,
          cor=REALCE_AZUL, borda=estilo.AZUL, lw=1.0)
    seta(ax, 55.0, meio, 56.5, meio)
    caixa(ax, 56.5, yc + 4, 14.5, hc - 8, "rede\nfeed-forward\n(transforma\ncada token)", fs=7.1, cor="#ffffff")
    rotulo(ax, 55.5, yc - 1.6, "cada parte soma a entrada e normaliza", fs=6.6, italico=True)
    rotulo(ax, 55.5, yc + hc + 1.6, "o mesmo bloco, empilhado\ndezenas de vezes", fs=6.8, italico=True)

    # 4. saída
    seta(ax, 72.5, meio, 76, meio)
    rotulo(ax, 87.5, 45.5, "4. Saída", fs=8.4, negrito=True, cor=estilo.TINTA)
    caixa(ax, 76, yc + hc - 6, 23, 6, "linear + softmax", fs=7.5, cor=estilo.CINZA_CLARO)
    rotulo(ax, 87.5, yc + hc - 9.2, "probabilidade do próximo token", fs=6.4, italico=True)
    for i, (tok, p) in enumerate((("SELECT", 0.80), ("WITH", 0.12), ("A", 0.05))):
        y = yc + 7.6 - i * 3.6
        rotulo(ax, 84, y, tok, fs=7.0, ha="right", mono=True, cor=estilo.TINTA)
        ax.add_patch(Rectangle((85, y - 1.1), 13 * p, 2.2, facecolor=estilo.AZUL if i == 0 else estilo.CINZA_MEDIO,
                               edgecolor="none", zorder=3))

    # volta: o token escolhido entra no fim da sequência
    linha(ax, [87.5, 87.5, 8.5], [yc - 2.0, 4.0, 4.0], cor=estilo.TINTA_3, tracejada=True, lw=0.7)
    seta(ax, 8.5, 4.0, 8.5, yc - 0.2, cor=estilo.TINTA_3, tracejada=True, lw=0.7)
    rotulo(ax, 48, 1.2, "o token escolhido é acrescentado ao fim da entrada, e o cálculo se repete até a consulta "
           "terminar", fs=6.8, italico=True)
    estilo.salvar(fig, saida, "transformer_decodificador")


def mcnemar(saida: Path) -> None:
    fig, ax = eixos(estilo.LARGURA, 2.1, ylim=(0, 36))
    x0, y0, w, h = 30, 3, 19, 12
    rotulo(ax, x0 + w, y0 + 2 * h + 7.2, "Técnica B", fs=7.4, negrito=True, cor=estilo.TINTA)
    rotulo(ax, x0 + w / 2, y0 + 2 * h + 2.8, "acerta", fs=7.0)
    rotulo(ax, x0 + 1.5 * w, y0 + 2 * h + 2.8, "erra", fs=7.0)
    rotulo(ax, x0 - 14, y0 + h, "Técnica A", fs=7.4, negrito=True, cor=estilo.TINTA)
    rotulo(ax, x0 - 1.5, y0 + 1.5 * h, "acerta", fs=7.0, ha="right")
    rotulo(ax, x0 - 1.5, y0 + 0.5 * h, "erra", fs=7.0, ha="right")
    celulas = {(0, 1): ("a", "as duas acertam", False), (1, 1): ("b", "só A acerta", True),
               (0, 0): ("c", "só B acerta", True), (1, 0): ("d", "as duas erram", False)}
    for (i, j), (letra, desc, disc) in celulas.items():
        x, y = x0 + i * w, y0 + j * h
        ax.add_patch(Rectangle((x, y), w, h, facecolor=REALCE if disc else "#ffffff",
                               edgecolor=estilo.LARANJA if disc else BORDA, linewidth=1.1 if disc else 0.7,
                               zorder=3 if disc else 2))
        ax.text(x + w / 2, y + h * 0.63, letra, ha="center", va="center", fontsize=10, fontweight="bold",
                style="italic", zorder=4)
        ax.text(x + w / 2, y + h * 0.25, desc, ha="center", va="center", fontsize=6.6, color=estilo.TINTA_2,
                zorder=4)
    rotulo(ax, x0 + 2 * w + 3, y0 + 1.5 * h, "b e c: as técnicas discordam.\nSó essas perguntas mostram\n"
           "qual técnica é melhor.", fs=6.6, ha="left", cor=estilo.LARANJA)
    rotulo(ax, x0 + 2 * w + 3, y0 + 0.5 * h, "a e d: as técnicas concordam.\nEssas perguntas não ajudam\n"
           "a compará-las.", fs=6.6, ha="left")
    estilo.salvar(fig, saida, "mcnemar")


def bootstrap(saida: Path) -> None:
    fig, ax = eixos(estilo.LARGURA, 2.15, ylim=(0, 40))
    cores = (estilo.AZUL, estilo.AQUA, "#eda100")
    # amostra original
    rotulo(ax, 9, 37, "1. Amostra original", fs=7.9, negrito=True, cor=estilo.TINTA)
    for b, cor in enumerate(cores):
        for k in range(4):
            ax.add_patch(Rectangle((1.5 + k * 3.8, 27 - b * 5.4), 3.2, 4.2, facecolor=cor, edgecolor="#ffffff",
                                   alpha=0.85, zorder=2))
            rotulo(ax, 3.1 + k * 3.8, 29.1 - b * 5.4, str(k + 1), fs=6.6, cor="#ffffff", negrito=True)
    rotulo(ax, 9, 9, "cada quadrado é uma\npergunta; a cor é o banco", fs=6.8, italico=True)
    seta(ax, 18.5, 22, 25, 22)
    # reamostras
    rotulo(ax, 40, 37, "2. Sorteios com reposição", fs=7.9, negrito=True, cor=estilo.TINTA)
    rng = np.random.default_rng(7)
    for r in range(3):
        yy = 29 - r * 7.2
        for b, cor in enumerate(cores):
            sorteio = np.sort(rng.integers(0, 4, size=4))
            for k, q in enumerate(sorteio):
                ax.add_patch(Rectangle((26 + b * 8.0 + k * 1.8, yy), 1.55, 4.0, facecolor=cor, edgecolor="#ffffff",
                                       alpha=0.85, zorder=2))
                rotulo(ax, 26.8 + b * 8.0 + k * 1.8, yy + 2.0, str(q + 1), fs=5.9, cor="#ffffff", negrito=True)
        rotulo(ax, 52, yy + 2, f"diferença {r + 1}", fs=7.0, ha="left")
    rotulo(ax, 38, 8.2, "a mesma pergunta pode sair\nmais de uma vez; cada banco\nmantém seu número de perguntas", fs=6.8,
           italico=True)
    seta(ax, 64, 22, 70, 22)
    # distribuição
    rotulo(ax, 84, 37, "3. Diferenças obtidas", fs=7.9, negrito=True, cor=estilo.TINTA)
    xs = np.linspace(-3, 3, 200)
    ys = np.exp(-xs ** 2 / 2)
    gx, gy, gw, gh = 71, 12, 27, 19
    px, py = gx + (xs + 3) / 6 * gw, gy + ys * gh
    ax.fill_between(px, gy, py, color=estilo.CINZA_MEDIO, zorder=1, linewidth=0)
    sel = (xs > -1.96) & (xs < 1.96)
    ax.fill_between(px[sel], gy, py[sel], color=estilo.AZUL, alpha=0.35, zorder=2, linewidth=0)
    linha(ax, [gx, gx + gw], [gy, gy], cor=estilo.TINTA_3, lw=0.6)
    rotulo(ax, gx + gw / 2, gy + gh * 0.3, "95% do meio", fs=7.3, negrito=True, cor=estilo.TINTA)
    rotulo(ax, gx + gw / 2, 6.5, "o trecho azul é o\nintervalo de confiança", fs=6.8, italico=True)
    estilo.salvar(fig, saida, "bootstrap")


def main(saida: Path) -> None:
    estilo.aplicar()
    transformer_decodificador(saida)
    mcnemar(saida)
    bootstrap(saida)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

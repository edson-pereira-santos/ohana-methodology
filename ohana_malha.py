"""Motor de malhas da Metodologia Ohana: a mesma rotina para qualquer área.

Cada exemplo é uma pasta com:

- malha.json: a árvore de indicadores, o VO e o VP de cada um e como cada
  indicador sai dos dados base (qual tabela, qual campo, qual cálculo, por
  quais colunas ele se abre);
- dados/*.csv: os dados base, uma linha por evento (tarefa, ligação, venda...);
- gerar_dados.py (opcional): gera os dados fictícios do exemplo;
- malha.en.json (opcional): os textos em inglês (títulos, nomes, unidades,
  valores dos dados). Com ele, o motor escreve também README.en.md e os
  gráficos *.en.png.

O motor lê a pasta, monta a malha, rastreia os meses pedidos e escreve o
README.md e os gráficos da pasta. Para usar com os seus dados, copie uma
pasta, troque os CSVs e ajuste o malha.json.

Regras de montagem:
- os grupos da árvore usam ohana.macro_normalizado (filhos de escalas e
  sentidos diferentes);
- a abertura de um indicador (por projeto, por pessoa...) usa ohana.macro, a
  Técnica de Cruzamento do artigo, porque os filhos têm a mesma unidade;
- período sem linha nos dados fica ausente (guia 5.3), salvo contagem e
  soma, em que nenhuma linha quer dizer zero.

Uso:
    python ohana_malha.py exemplos/areas/callcenter          # monta e escreve README e gráficos
    python ohana_malha.py exemplos/areas/callcenter --gerar  # gera os dados antes
    python ohana_malha.py --todos [--gerar]                  # todos os exemplos
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from statistics import fmean

import ohana as oh

RAIZ = Path(__file__).resolve().parent
CALCULOS = ("media", "percentual", "todos", "contagem", "soma", "razao")
AZUL, CINZA, FUNDO, ALERTA, TEXTO = "#2743C7", "#8A8798", "#F8F9FB", "#B5179E", "#1B1830"
DPI = 110

MESES = {
    "pt": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
           "agosto", "setembro", "outubro", "novembro", "dezembro"],
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
}

# Textos fixos dos relatórios e gráficos, por idioma.
T = {
    "pt": {
        "readme": "README.md", "sufixo_png": "", "outro_idioma": "[English version](README.en.md)",
        "todos": "Todos os exemplos", "indice": "README.md",
        "ficticio": "Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. "
                    "Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.",
        "malha": "A malha",
        "contagem_aberta": "A malha acompanha {n} indicadores. Somando os {g} grupos acima deles e as {a} "
                           "aberturas abaixo ({por}), são {t} indicadores em {k} níveis ({niveis}). "
                           "Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada {por1}.",
        "contagem_simples": "A malha acompanha {n} indicadores. Somando os {g} grupos acima deles, "
                            "são {t} indicadores em {k} níveis ({niveis}).",
        "cab_ind": "| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |",
        "tipos": {"situacional": "sim/não", "numerico": "numérico", "percentual": "percentual"},
        "sim": "sim", "nao": "não", "por": "por", "e": "e",
        "calc": {"media": "média de `{campo}`", "percentual": "% das linhas com `{campo}` = 1",
                 "todos": "1 (sim) se todas as linhas têm `{campo}` = 1, senão 0 (não)",
                 "contagem": "número de linhas", "soma": "soma de `{campo}`",
                 "razao": "soma de `{campo}` / soma de `{campo_base}`, em %"},
        "so_linhas": ", só linhas com ", "vezes": ", vezes ", "mais": " mais ",
        "dados_base": "Dados base em `dados/`:", "linhas": "linhas",
        "painel": "Painel macro",
        "foi_de": "**{topo}** foi de {a} em {ant} para {b} em {mes} (variação de {d} pontos).",
        "rastrear": "O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:",
        "passo": "{k}. {nome}: DPP {a} para {b}",
        "img_rastr": "Rastreamento de {mes}", "img_imp": "Impacto no topo em {mes}",
        "base": "Os dados base por trás do último indicador do caminho, em {mes}:",
        "impacto": "Os indicadores da ponta que mais tiraram de {topo} em {mes} (`impacto_no_topo`, em pontos de DPP):",
        "como_ler": "Como ler", "como_rodar": "Como rodar", "da_raiz": "Da raiz do repositório:",
        "cmd_gerar": "# gera os dados, monta a malha, escreve este README",
        "cmd_so": "# só monta e escreve, com os CSVs que estiverem em dados/",
        "seus_dados": "Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.",
        "g_painel": "{titulo}: painel macro em DPP (0 = péssimo, 100 = ótimo). Linhas rosa: meses analisados. Dados fictícios.",
        "g_nivel": "Nível {k}: {nome}", "g_fim": "fim: indicador da ponta.\nAbaixo dele, os dados base.",
        "g_contrib": "quanto cada filho moveu o DPP do pai (pontos)",
        "g_rastr": "{titulo}, {mes}: do topo ao indicador da ponta, sempre pelo filho que mais puxou para baixo",
        "g_imp_x": "pontos de DPP que moveu em {topo}",
        "g_imp": "{mes}: os indicadores da ponta que mais puxaram o topo (em rosa: {marca})",
        "dec": ",", "mil": ".",
    },
    "en": {
        "readme": "README.en.md", "sufixo_png": ".en", "outro_idioma": "[Versão em português](README.md)",
        "todos": "All examples", "indice": "README.en.md",
        "ficticio": "All data is fictional, generated by `gerar_dados.py` with a fixed seed. "
                    "The optimal and worst values are fictional too: each team sets its own.",
        "malha": "The tree",
        "contagem_aberta": "The tree tracks {n} indicators. Adding the {g} groups above them and the {a} "
                           "breakdowns below ({por}), it has {t} indicators in {k} levels ({niveis}). "
                           "Each breakdown is the same indicator, computed only on the rows of each {por1}.",
        "contagem_simples": "The tree tracks {n} indicators. Adding the {g} groups above them, "
                            "it has {t} indicators in {k} levels ({niveis}).",
        "cab_ind": "| Indicator | Type | Optimal | Worst | Unit | Computed from base data |",
        "tipos": {"situacional": "yes/no", "numerico": "numeric", "percentual": "percentage"},
        "sim": "yes", "nao": "no", "por": "by", "e": "and",
        "calc": {"media": "mean of `{campo}`", "percentual": "% of rows with `{campo}` = 1",
                 "todos": "1 (yes) if every row has `{campo}` = 1, else 0 (no)",
                 "contagem": "number of rows", "soma": "sum of `{campo}`",
                 "razao": "sum of `{campo}` / sum of `{campo_base}`, in %"},
        "so_linhas": ", only rows with ", "vezes": ", times ", "mais": " plus ",
        "dados_base": "Base data in `dados/` (column names are in Portuguese, as in the CSV files):", "linhas": "rows",
        "painel": "Macro dashboard",
        "foi_de": "**{topo}** went from {a} in {ant} to {b} in {mes} (a change of {d} points).",
        "rastrear": "`rastrear` (trace) walks down through the child that pulled hardest at each level:",
        "passo": "{k}. {nome}: DPP {a} to {b}",
        "img_rastr": "{mes} trace", "img_imp": "Impact on the top in {mes}",
        "base": "The base data behind the last indicator on the path, in {mes}:",
        "impacto": "The leaf indicators that took the most from {topo} in {mes} (`impacto_no_topo`, in DPP points):",
        "como_ler": "How to read it", "como_rodar": "How to run", "da_raiz": "From the repository root:",
        "cmd_gerar": "# generates the data, builds the tree, writes the READMEs",
        "cmd_so": "# only builds and writes, using the CSV files in dados/",
        "seus_dados": "To use your own data: copy this folder, replace the CSV files in `dados/` and adjust `malha.json` and `malha.en.json`.",
        "g_painel": "{titulo}: macro dashboard in DPP (0 = worst, 100 = optimal). Pink lines: months analyzed. Fictional data.",
        "g_nivel": "Level {k}: {nome}", "g_fim": "end: leaf indicator.\nBelow it, the base data.",
        "g_contrib": "how much each child moved the parent's DPP (points)",
        "g_rastr": "{titulo}, {mes}: from the top to the leaf indicator, always through the child that pulled hardest",
        "g_imp_x": "DPP points moved in {topo}",
        "g_imp": "{mes}: the leaf indicators that pulled the top down most (pink: {marca})",
        "dec": ".", "mil": ",",
    },
}


# ---------------------------------------------------------------- leitura

def _valor(texto: str):
    for conv in (int, float):
        try:
            return conv(texto)
        except ValueError:
            pass
    return texto


def ler_csv(caminho: Path) -> list[dict]:
    with caminho.open(encoding="utf-8", newline="") as f:
        return [{k: _valor(v) for k, v in linha.items()} for linha in csv.DictReader(f)]


def gravar_tabelas(pasta: Path, tabelas: dict[str, list[dict]]) -> None:
    (pasta / "dados").mkdir(exist_ok=True)
    for nome, linhas in tabelas.items():
        with (pasta / "dados" / f"{nome}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(linhas[0]))
            w.writeheader()
            w.writerows(linhas)


def gerar(pasta: Path) -> None:
    """Roda pasta/gerar_dados.py (função gerar()) e grava os CSVs."""
    spec = importlib.util.spec_from_file_location(f"gerador_{pasta.name}", pasta / "gerar_dados.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    gravar_tabelas(pasta, modulo.gerar())


def _traduzir_valor(v, mapa: list[tuple[str, str]]):
    """Traduz um valor de texto dos dados: 'Projeto C' -> 'Project C'."""
    if not isinstance(v, str):
        return v
    import re
    for de, para in mapa:   # do termo mais longo para o mais curto, palavra inteira
        v = re.sub(rf"(?<!\w){re.escape(de)}(?!\w)", para, v)
    return v


def _sobrepor(config: dict, extra: dict) -> dict:
    """Aplica os textos de malha.<idioma>.json sobre o malha.json."""
    c = json.loads(json.dumps(config))
    for chave in ("titulo", "descricao", "leitura", "rotulos", "colunas"):
        if chave in extra:
            c[chave] = extra[chave]
    for k, v in extra.get("indicadores", {}).items():
        c["indicadores"][k].update(v)
    for k, v in extra.get("tabelas", {}).items():
        c["tabelas"][k].update(v)
    for item, novo in zip(c["analisar"], extra.get("analisar", [])):
        item.update(novo)
    grupos = extra.get("grupos", {})

    def renomear(no):
        if isinstance(no, dict):
            no["nome"] = grupos.get(no["nome"], no["nome"])
            for f in no["filhos"]:
                renomear(f)

    renomear(c["arvore"])
    c["valores"] = extra.get("valores", {})
    return c


def idiomas(pasta: str | Path) -> list[str]:
    return ["pt"] + (["en"] if (Path(pasta) / "malha.en.json").exists() else [])


def carregar(pasta: str | Path, idioma: str = "pt") -> tuple[dict, dict[str, list[dict]]]:
    pasta = Path(pasta)
    config = json.loads((pasta / "malha.json").read_text(encoding="utf-8"))
    tabelas = {nome: ler_csv(pasta / "dados" / f"{nome}.csv") for nome in config["tabelas"]}
    if idioma != "pt":
        extra = json.loads((pasta / f"malha.{idioma}.json").read_text(encoding="utf-8"))
        config = _sobrepor(config, extra)
        mapa = sorted(config["valores"].items(), key=lambda x: -len(x[0]))
        tabelas = {n: [{k: _traduzir_valor(v, mapa) for k, v in x.items()} for x in t]
                   for n, t in tabelas.items()}
    config["idioma"] = idioma
    return config, tabelas


# ---------------------------------------------------------------- montagem

@dataclass
class Malha:
    topo: oh.Indicador
    config: dict
    tabelas: dict[str, list[dict]]
    # nome do indicador da ponta -> (chave no malha.json, filtros da abertura)
    origem: dict[str, tuple[str, dict]] = field(default_factory=dict)
    grupos: list[oh.Indicador] = field(default_factory=list)

    @property
    def periodos(self) -> list[str]:
        return self.config["periodos"]

    @property
    def idioma(self) -> str:
        return self.config.get("idioma", "pt")

    def indice(self, periodo: str) -> int:
        return self.periodos.index(periodo)


def _agregar(cfg: dict, linhas: list[dict]):
    calc = cfg["calculo"]
    if not linhas:
        bruto = cfg.get("sem_dados", 0 if calc in ("contagem", "soma") else None)
        if bruto is None:
            return None
    elif calc == "media":
        bruto = fmean(x[cfg["campo"]] for x in linhas)
    elif calc == "percentual":
        bruto = 100 * fmean(x[cfg["campo"]] for x in linhas)
    elif calc == "todos":
        bruto = float(all(x[cfg["campo"]] for x in linhas))
    elif calc == "contagem":
        bruto = len(linhas)
    elif calc == "soma":
        bruto = sum(x[cfg["campo"]] for x in linhas)
    elif calc == "razao":
        base = sum(x[cfg["campo_base"]] for x in linhas)
        if not base:
            return None
        bruto = 100 * sum(x[cfg["campo"]] for x in linhas) / base
    else:
        raise ValueError(f"cálculo {calc!r}: use um de {CALCULOS}")
    return cfg.get("mais", 0) + cfg.get("fator", 1) * bruto


def montar(config: dict, tabelas: dict[str, list[dict]]) -> Malha:
    """Monta a malha descrita no malha.json sobre os dados base."""
    per_col = config.get("coluna_periodo", "mes")
    n = len(config["periodos"])
    malha = Malha(None, config, tabelas)

    def valores_de_coluna(col):   # primeiro nível da abertura: tudo o que aparece nos dados
        return sorted({x[col] for t in tabelas.values() for x in t if col in x})

    def serie(cfg, linhas):
        por = [[] for _ in range(n)]
        for x in linhas:
            por[x[per_col] - 1].append(x)
        return [_agregar(cfg, g) for g in por]

    def folha(chave, cfg, linhas, filtros):
        sufixo = " / ".join(str(v) for v in filtros.values())
        nome = f"{cfg['nome']} / {sufixo}" if sufixo else cfg["nome"]
        valores = serie(cfg, linhas)
        if all(v is None for v in valores):
            return None   # nada coletado no ano: fica fora da malha (guia 5.3)
        malha.origem[nome] = (chave, dict(filtros))
        return oh.Indicador(nome, cfg["tipo"], cfg["vo"], cfg["vp"], valores,
                            fonte=cfg.get("unidade"), cadencia="mensal")

    def abrir(chave, cfg, linhas, colunas, filtros):
        if not colunas:
            return folha(chave, cfg, linhas, filtros)
        col, resto = colunas[0], colunas[1:]
        opcoes = valores_de_coluna(col) if not filtros else sorted({x[col] for x in linhas})
        filhos = [abrir(chave, cfg, [x for x in linhas if x[col] == v], resto, {**filtros, col: v})
                  for v in opcoes]
        filhos = [f for f in filhos if f is not None]
        if not filhos:
            return None
        if len(filhos) == 1:
            return filhos[0]
        sufixo = " / ".join(str(v) for v in filtros.values())
        return oh.macro(f"{cfg['nome']} / {sufixo}" if sufixo else cfg["nome"], filhos)

    def indicador(chave):
        cfg = config["indicadores"][chave]
        linhas = [x for x in tabelas[cfg["tabela"]]
                  if all(x[c] == v for c, v in cfg.get("filtro", {}).items())]
        ind = abrir(chave, cfg, linhas, cfg.get("abrir_por", []), {})
        if ind is None:
            raise ValueError(f"{chave}: nenhum dado")
        return ind

    def no(item):
        if isinstance(item, str):
            return indicador(item)
        g = oh.macro_normalizado(item["nome"], [no(f) for f in item["filhos"]])
        malha.grupos.append(g)
        return g

    malha.topo = no(config["arvore"])
    ids = {id(g) for g in malha.grupos}   # do topo para baixo, nível a nível
    malha.grupos = [i for nivel in niveis(malha.topo) for i in nivel if id(i) in ids]
    return malha


def niveis(topo: oh.Indicador) -> list[list[oh.Indicador]]:
    saida, atual = [], [topo]
    while atual:
        saida.append(atual)
        atual = [f for i in atual for f in (i.componentes or i.filhos)]
    return saida


def contagem(malha: Malha) -> dict:
    """Quantos indicadores medidos, grupos e aberturas a malha tem."""
    camadas = niveis(malha.topo)
    total = sum(len(x) for x in camadas)
    medidos = len(malha.config["indicadores"])
    grupos = len(malha.grupos)
    return {"medidos": medidos, "grupos": grupos, "aberturas": total - medidos - grupos,
            "total": total, "niveis": len(camadas), "por_nivel": [len(x) for x in camadas]}


# ---------------------------------------------------------------- leitura dos resultados

def _dpp(ind: oh.Indicador, v: float) -> float:
    return oh.distanciamento(v, ind.valor_otimo, ind.valor_pessimo)["DPP"]


def extenso(periodo: str, idioma: str = "pt") -> str:
    return dict(zip(oh.MESES, MESES[idioma])).get(periodo, periodo)


def num(x: float, casas: int = 1, idioma: str = "pt") -> str:
    if round(x, casas) == 0:
        x = 0.0   # evita "-0,0"
    t = T[idioma]
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", t["dec"]).replace("X", t["mil"])


def pct(x: float, idioma: str = "pt") -> str:
    if math.isinf(x):
        return "inf"
    return num(100 * x, 1, idioma) + "%"


def linhas_base(malha: Malha, nome_folha: str, periodo: int, n: int = 3) -> list[dict]:
    """As n piores linhas de dados base por trás de um indicador da ponta no
    período, e as linhas para as quais elas apontam (campo aponta_para)."""
    if nome_folha not in malha.origem:
        return []
    chave, filtros = malha.origem[nome_folha]
    cfg = malha.config["indicadores"][chave]
    tab = malha.config["tabelas"][cfg["tabela"]]
    per_col = malha.config.get("coluna_periodo", "mes")
    linhas = [x for x in malha.tabelas[cfg["tabela"]]
              if x[per_col] == periodo + 1
              and all(x[c] == v for c, v in {**cfg.get("filtro", {}), **filtros}.items())]
    if "campo" in cfg:
        pior_e_maior = cfg["vo"] < cfg["vp"]
        linhas = sorted(linhas, key=lambda x: x[cfg["campo"]], reverse=pior_e_maior)
    piores = linhas[:n]
    seta = tab.get("aponta_para")
    if seta:
        alvos = {x[seta] for x in piores if x.get(seta) not in ("", None)}
        piores += [x for x in malha.tabelas[cfg["tabela"]] if x[tab["id"]] in alvos]
    if tab.get("mostrar"):   # colunas sensíveis ficam de fora do relatório
        cols = list(dict.fromkeys(tab["mostrar"] + list(cfg.get("filtro", {})) +
                                  ([cfg["campo"]] if "campo" in cfg else [])))
        piores = [{c: x[c] for c in cols} for x in piores]
    return piores


def resumo_periodo(malha: Malha, periodo: str) -> dict:
    p = malha.indice(periodo)
    topo = malha.topo
    caminho = oh.rastrear(topo, p)
    return {
        "periodo": p,
        "topo_antes": topo.serie[p - 1], "topo_agora": topo.serie[p],
        "caminho": caminho,
        "impacto": oh.impacto_no_topo(topo, p),
        "base": linhas_base(malha, caminho[-1]["nome"], p),
    }


# ---------------------------------------------------------------- gráficos

def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _eixo(ax):
    ax.set_facecolor(FUNDO)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.tick_params(colors=TEXTO, labelsize=7)


def _curto(nome: str) -> str:
    return nome.split(" / ")[-1] if " / " in nome else nome


def _rotulos_meses(malha: Malha) -> list[str]:
    return [extenso(x, malha.idioma)[0] for x in malha.periodos]


def grafico_painel(malha: Malha, destaques: list[int], caminho_png: Path) -> None:
    """Painel macro: o topo e cada grupo da árvore, em DPP (0 = péssimo, 100 = ótimo)."""
    plt = _plt()
    t = T[malha.idioma]
    itens = malha.grupos
    cols = min(4, len(itens))
    lins = math.ceil(len(itens) / cols)
    fig, axs = plt.subplots(lins, cols, figsize=(3.4 * cols, 2.6 * lins), squeeze=False, sharey=True)
    fig.patch.set_facecolor(FUNDO)
    rot = _rotulos_meses(malha)
    for ax, ind in zip(axs.flat, itens):
        _eixo(ax)
        ax.axhspan(0, 100, color="#E3E2EA", alpha=0.5, lw=0)
        y = [math.nan if v is None else 100 * v for v in ind.serie]
        topo = ind is malha.topo
        ax.plot(range(len(y)), y, color=AZUL if topo else CINZA, lw=2.2 if topo else 1.6, marker="o", ms=3)
        for m in destaques:
            ax.axvline(m, color=ALERTA, lw=0.8, ls=":")
        ax.set_title(ind.nome, fontsize=9, loc="left", color=TEXTO, fontweight="bold" if topo else None)
        ax.set_xticks(range(len(rot)), rot, fontsize=7)
        ax.set_ylim(min(-5, min((v for v in y if not math.isnan(v)), default=0) - 5), 115)
    for ax in list(axs.flat)[len(itens):]:
        ax.set_visible(False)
    for ax in axs[:, 0]:
        ax.set_ylabel("DPP (%)", fontsize=8, color=TEXTO)
    fig.suptitle(t["g_painel"].format(titulo=malha.config["titulo"]), x=0.01, ha="left", fontsize=10, color=TEXTO)
    fig.tight_layout()
    fig.savefig(caminho_png, dpi=DPI, facecolor=FUNDO)
    plt.close(fig)


def grafico_rastreamento(malha: Malha, r: dict, caminho_png: Path) -> None:
    plt = _plt()
    t = T[malha.idioma]
    caminho, p = r["caminho"], r["periodo"]
    n = len(caminho)
    fig, axs = plt.subplots(n, 2, figsize=(12, 1.8 * n + 0.4), squeeze=False,
                            gridspec_kw={"width_ratios": [1.3, 1]})
    fig.patch.set_facecolor(FUNDO)
    rot = _rotulos_meses(malha)
    for k, passo in enumerate(caminho):
        ind = passo["indicador"]
        ax = axs[k][0]
        _eixo(ax)
        dpp = [math.nan if v is None else 100 * _dpp(ind, v) for v in ind.serie]
        ax.axhspan(0, 100, color="#E3E2EA", alpha=0.5, lw=0)
        ax.plot(range(len(dpp)), dpp, color=AZUL, lw=1.8, marker="o", ms=3)
        ax.plot([p], [dpp[p]], marker="o", ms=8, color=ALERTA)
        ax.set_title(t["g_nivel"].format(k=k + 1, nome=ind.nome), fontsize=9, loc="left", color=TEXTO)
        ax.set_xticks(range(len(rot)), rot, fontsize=7)
        ax2 = axs[k][1]
        _eixo(ax2)
        filhos = passo["filhos"][:5]
        if not filhos:
            ax2.axis("off")
            ax2.text(0, 0.5, t["g_fim"], fontsize=9, color=TEXTO)
            continue
        escolhido = caminho[k + 1]["nome"] if k + 1 < n else None
        vals = [100 * f["contribuicao"] for f in filhos]
        ax2.barh(range(len(vals)), vals, height=0.6,
                 color=[ALERTA if f["nome"] == escolhido else CINZA for f in filhos])
        ax2.set_yticks(range(len(vals)), [_curto(f["nome"]) for f in filhos], fontsize=8)
        ax2.invert_yaxis()
        ax2.axvline(0, color="#333", lw=0.6)
        if k == 0:
            ax2.set_title(t["g_contrib"], fontsize=8, loc="left", color=TEXTO)
    fig.suptitle(t["g_rastr"].format(titulo=malha.config["titulo"], mes=extenso(malha.periodos[p], malha.idioma)),
                 x=0.01, ha="left", fontsize=10, color=TEXTO)
    fig.tight_layout()
    fig.savefig(caminho_png, dpi=DPI, facecolor=FUNDO)
    plt.close(fig)


def grafico_impacto(malha: Malha, r: dict, caminho_png: Path, n: int = 8) -> None:
    plt = _plt()
    t = T[malha.idioma]
    itens = r["impacto"][:n]
    _, filtros = malha.origem.get(r["caminho"][-1]["nome"], ("", {}))
    marca = str(next(iter(filtros.values()))) if filtros else r["caminho"][-1]["nome"]
    fig, ax = plt.subplots(figsize=(9, 0.38 * len(itens) + 1.2))
    fig.patch.set_facecolor(FUNDO)
    _eixo(ax)
    vals = [100 * x["impacto"] for x in itens]
    ax.barh(range(len(vals)), vals, height=0.6, color=[ALERTA if marca in x["nome"] else CINZA for x in itens])
    ax.set_yticks(range(len(vals)), [x["nome"] for x in itens], fontsize=8)
    ax.invert_yaxis()
    ax.axvline(0, color="#333", lw=0.6)
    for k, v in enumerate(vals):
        ax.text(v, k, f" {num(v, 1, malha.idioma)} ", va="center", ha="right" if v < 0 else "left",
                fontsize=7, color=TEXTO)
    lim = max(abs(v) for v in vals) * 1.3 or 1
    ax.set_xlim(-lim, max(0.5, max(vals) * 1.3))
    ax.set_xlabel(t["g_imp_x"].format(topo=malha.topo.nome), fontsize=8, color=TEXTO)
    mes = extenso(malha.periodos[r["periodo"]], malha.idioma)
    fig.suptitle(t["g_imp"].format(mes=mes[0].upper() + mes[1:], marca=marca),
                 x=0.01, ha="left", fontsize=10, color=TEXTO)
    fig.tight_layout()
    fig.savefig(caminho_png, dpi=DPI, facecolor=FUNDO)
    plt.close(fig)


# ---------------------------------------------------------------- README do exemplo

def _lista(itens: list[str], t: dict) -> str:
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + f" {t['e']} " + itens[-1]


def _arvore_texto(config: dict) -> str:
    t = T[config.get("idioma", "pt")]
    rotulos = config.get("rotulos", {})
    linhas = []

    def rot(item):
        if isinstance(item, str):
            cfg = config["indicadores"][item]
            notas = [t["tipos"]["situacional"]] if cfg["tipo"] == "situacional" else []
            if cfg.get("abrir_por"):
                notas.append(f"{t['por']} " + _lista([rotulos.get(x, x) for x in cfg["abrir_por"]], t))
            return cfg["nome"] + (f" ({'; '.join(notas)})" if notas else "")
        return item["nome"]

    def desce(item, prefixo, ultimo, raiz=False):
        if raiz:
            linhas.append(rot(item))
        else:
            linhas.append(prefixo + ("└── " if ultimo else "├── ") + rot(item))
        if isinstance(item, dict):
            novo = prefixo if raiz else prefixo + ("    " if ultimo else "│   ")
            for k, f in enumerate(item["filhos"]):
                desce(f, novo, k == len(item["filhos"]) - 1)

    desce(config["arvore"], "", True, raiz=True)
    return "\n".join(linhas)


def _tabela_md(linhas: list[dict], nomes: dict | None = None) -> str:
    if not linhas:
        return ""
    cols = list(linhas[0])
    nomes = nomes or {}
    saida = ["| " + " | ".join(nomes.get(c, c) for c in cols) + " |", "|" + "---|" * len(cols)]
    for x in linhas:
        saida.append("| " + " | ".join(str(x[c]) if x[c] != "" else "-" for c in cols) + " |")
    return "\n".join(saida)


def _rel(pasta: Path, alvo: Path) -> str:
    return Path(os.path.relpath(alvo, pasta.resolve())).as_posix()


def _num_curto(x: float, idioma: str) -> str:
    texto = num(x, 2, idioma)
    dec = T[idioma]["dec"]
    return texto.rstrip("0").rstrip(dec) if dec in texto else texto


def escrever_readme(pasta: Path, malha: Malha, resultados: list[dict]) -> str:
    c = malha.config
    idioma = malha.idioma
    t = T[idioma]
    sx = t["sufixo_png"]
    rel = pasta.resolve().relative_to(RAIZ).as_posix()
    ct = contagem(malha)
    rotulos = c.get("rotulos", {})

    s = [f"# {c['titulo']}", "",
         f"[{t['todos']}]({_rel(pasta, RAIZ / 'exemplos' / t['indice'])}) · {t['outro_idioma']}", "",
         c["descricao"], "", t["ficticio"], ""]
    niveis_txt = " + ".join(str(x) for x in ct["por_nivel"])
    if ct["aberturas"]:
        colunas = list(dict.fromkeys(col for cfg in c["indicadores"].values() for col in cfg.get("abrir_por", [])))
        cols_txt = list(dict.fromkeys(rotulos.get(x, x) for x in colunas))
        frase = t["contagem_aberta"].format(n=ct["medidos"], g=ct["grupos"], a=ct["aberturas"],
                                            por=f"{t['por']} " + _lista(cols_txt, t), por1=_lista(cols_txt, {"e": "ou" if idioma == "pt" else "or"}),
                                            t=ct["total"], k=ct["niveis"], niveis=niveis_txt)
    else:
        frase = t["contagem_simples"].format(n=ct["medidos"], g=ct["grupos"], t=ct["total"],
                                             k=ct["niveis"], niveis=niveis_txt)
    s += [f"## {t['malha']}", "", frase, "", "```", _arvore_texto(c), "```", ""]
    s += [t["cab_ind"], "|---|---|---|---|---|---|"]
    for cfg in c["indicadores"].values():
        calc = t["calc"][cfg["calculo"]].format(**cfg)
        extra = ""
        if cfg.get("filtro"):
            extra += t["so_linhas"] + ", ".join(f"`{k}` = {v}" for k, v in cfg["filtro"].items())
        if cfg.get("fator", 1) != 1 or cfg.get("mais", 0):
            extra += t["vezes"] + num(cfg.get("fator", 1), 4, idioma).rstrip("0").rstrip(t["dec"])
            extra += t["mais"] + num(cfg["mais"], 1, idioma) if cfg.get("mais") else ""
        tipo = t["tipos"][cfg["tipo"]]
        vo, vp = ((t["sim"], t["nao"]) if cfg["tipo"] == "situacional"
                  else (_num_curto(cfg["vo"], idioma), _num_curto(cfg["vp"], idioma)))
        s.append(f"| {cfg['nome']} | {tipo} | {vo} | {vp} | {cfg.get('unidade', '')} | "
                 f"`{cfg['tabela']}`: {calc}{extra} |")
    s += ["", t["dados_base"], ""]
    for nome, tab in c["tabelas"].items():
        s.append(f"- `{nome}.csv`: {num(len(malha.tabelas[nome]), 0, idioma)} {t['linhas']}. {tab.get('descricao', '')}")
    s += ["", f"## {t['painel']}", "", f"![{t['painel']}](painel{sx}.png)", ""]
    for r, item in zip(resultados, c["analisar"]):
        chave_mes = malha.periodos[r["periodo"]]
        mes = extenso(chave_mes, idioma)
        ant = extenso(malha.periodos[r["periodo"] - 1], idioma)
        d_topo = 100 * (r["topo_agora"] - r["topo_antes"])
        s += [f"## {mes[0].upper() + mes[1:]}: {item['titulo']}", "", item["texto"], "",
              t["foi_de"].format(topo=malha.topo.nome, a=pct(r["topo_antes"], idioma), ant=ant,
                                 b=pct(r["topo_agora"], idioma), mes=mes, d=num(d_topo, 1, idioma)), "",
              t["rastrear"], ""]
        for k, passo in enumerate(r["caminho"]):
            ind = passo["indicador"]
            s.append(t["passo"].format(k=k + 1, nome=passo["nome"], a=pct(_dpp(ind, passo["antes"]), idioma),
                                       b=pct(_dpp(ind, passo["agora"]), idioma)))
        s += ["", f"![{t['img_rastr'].format(mes=mes)}](rastreamento_{chave_mes}{sx}.png)", ""]
        if r["base"]:
            s += [t["base"].format(mes=mes), "", _tabela_md(r["base"], c.get("colunas")), ""]
        s += [t["impacto"].format(topo=malha.topo.nome, mes=mes), ""]
        for x in r["impacto"][:5]:
            s.append(f"- {x['nome']}: {num(100 * x['impacto'], 2, idioma)}")
        s += ["", f"![{t['img_imp'].format(mes=mes)}](impacto_{chave_mes}{sx}.png)", ""]
    if c.get("leitura"):
        s += [f"## {t['como_ler']}", "", c["leitura"], ""]
    s += [f"## {t['como_rodar']}", "", t["da_raiz"], "", "```bash",
          f"python ohana_malha.py {rel} --gerar   {t['cmd_gerar']}",
          f"python ohana_malha.py {rel}           {t['cmd_so']}",
          "```", "", t["seus_dados"], ""]
    texto = "\n".join(s)
    (pasta / t["readme"]).write_text(texto, encoding="utf-8")
    return texto


# ---------------------------------------------------------------- execução

def rodar(pasta: str | Path, gerar_dados: bool = False, escrever: bool = True,
          idioma: str = "pt") -> tuple[Malha, list[dict]]:
    """Monta a malha da pasta no idioma pedido. Com escrever=True, escreve o
    README e os gráficos de todos os idiomas que a pasta tiver."""
    pasta = Path(pasta)
    if gerar_dados:
        gerar(pasta)
    saida = None
    for lingua in (idiomas(pasta) if escrever else [idioma]):
        config, tabelas = carregar(pasta, lingua)
        malha = montar(config, tabelas)
        resultados = [resumo_periodo(malha, item["periodo"]) for item in config["analisar"]]
        if escrever:
            sx = T[lingua]["sufixo_png"]
            grafico_painel(malha, [r["periodo"] for r in resultados], pasta / f"painel{sx}.png")
            for r in resultados:
                mes = malha.periodos[r["periodo"]]
                grafico_rastreamento(malha, r, pasta / f"rastreamento_{mes}{sx}.png")
                grafico_impacto(malha, r, pasta / f"impacto_{mes}{sx}.png")
            escrever_readme(pasta, malha, resultados)
        if lingua == idioma:
            saida = (malha, resultados)
    return saida


INDICE = {
    "pt": {
        "arquivo": "README.md", "titulo": "Exemplos de uso", "outro": "[English version](README.en.md)",
        "intro": ["Todos os exemplos usam a mesma rotina (`ohana_malha.py`) e os mesmos cálculos (`ohana.py`). "
                  "O que muda de um para outro são os dados base, a árvore de indicadores no `malha.json` e o resultado. "
                  "Todos os dados são fictícios.",
                  "Em cada exemplo, um problema pequeno na operação (uma pessoa, uma tarefa, um sim/não) é escondido nos dados. "
                  "O README de cada pasta mostra o painel macro, o caminho do `rastrear` do topo até o problema "
                  "e os indicadores da ponta que mais pesaram no mês seguinte.",
                  "Cada exemplo acompanha 8 indicadores medidos. Acima deles ficam os grupos e o indicador geral; "
                  "abaixo, as aberturas por unidade e por pessoa. A coluna \"Na malha\" conta tudo isso."],
        "grupos": ("Exemplos macro", "Exemplos por área"),
        "cab": "| Exemplo | Medidos | Na malha | Níveis | O problema pequeno | Onde o `rastrear` chega |",
        "topo": "topo: {d} pontos",
        "fim": ["## Como rodar", "", "Da raiz do repositório:", "", "```bash",
                "python ohana_malha.py --todos --gerar   # gera os dados e escreve os README e gráficos de todos",
                "python ohana_malha.py exemplos/areas/financeiro   # um só, com os CSVs que estiverem em dados/",
                "```", "", "## Para montar a sua malha", "",
                "1. Copie a pasta do exemplo mais parecido com a sua área.",
                "2. Troque os CSVs de `dados/` pelos seus. Cada tabela precisa de uma coluna `mes` (1 a 12) "
                "e uma linha por evento: tarefa, ligação, venda, pagamento.",
                "3. No `malha.json`, ajuste a árvore, o valor ótimo e o valor péssimo de cada indicador, "
                "o cálculo (`media`, `percentual`, `todos`, `contagem`, `soma`, `razao`) e as colunas de `abrir_por`.",
                "4. Rode `python ohana_malha.py <sua pasta>`. O `malha.en.json` é opcional: só serve para o relatório em inglês.",
                "", "O valor ótimo e o valor péssimo de cada indicador são definidos pela equipe, como pede o guia. "
                "Os dos exemplos são fictícios.", ""],
    },
    "en": {
        "arquivo": "README.en.md", "titulo": "Usage examples", "outro": "[Versão em português](README.md)",
        "intro": ["Every example uses the same routine (`ohana_malha.py`) and the same calculations (`ohana.py`). "
                  "What changes between them is the base data, the indicator tree in `malha.json` and the result. "
                  "All data is fictional.",
                  "In each example, a small operational problem (one person, one task, one yes/no) is hidden in the data. "
                  "Each folder's README shows the macro dashboard, the `rastrear` path from the top down to the problem "
                  "and the leaf indicators that weighed most in the following month.",
                  "Each example tracks 8 measured indicators. Above them sit the groups and the overall indicator; "
                  "below them, the breakdowns by unit and by person. The \"In the tree\" column counts all of these."],
        "grupos": ("General examples", "Examples by area"),
        "cab": "| Example | Measured | In the tree | Levels | The small problem | Where `rastrear` ends |",
        "topo": "top: {d} points",
        "fim": ["## How to run", "", "From the repository root:", "", "```bash",
                "python ohana_malha.py --todos --gerar   # generates the data and writes every README and chart",
                "python ohana_malha.py exemplos/areas/financeiro   # a single one, using the CSV files in dados/",
                "```", "", "## Building your own tree", "",
                "1. Copy the folder of the example closest to your area.",
                "2. Replace the CSV files in `dados/` with yours. Each table needs a `mes` (month, 1 to 12) column "
                "and one row per event: task, call, sale, payment.",
                "3. In `malha.json`, adjust the tree, each indicator's optimal and worst values, "
                "the calculation (`media`, `percentual`, `todos`, `contagem`, `soma`, `razao`: mean, percentage, all, "
                "count, sum, ratio) and the `abrir_por` (break down by) columns.",
                "4. Run `python ohana_malha.py <your folder>`. `malha.en.json` holds the English texts and is optional.",
                "", "Each indicator's optimal and worst values are set by the team, as the guide asks. "
                "The ones in the examples are fictional.", ""],
    },
}


def escrever_indice(feitos: list[tuple[Path, dict[str, tuple[Malha, list[dict]]]]]) -> None:
    """exemplos/README.md e README.en.md: a lista dos exemplos, com o que cada um mostra."""
    for idioma, ix in INDICE.items():
        s = [f"# {ix['titulo']}", "", ix["outro"], ""]
        for par in ix["intro"]:
            s += [par, ""]
        filtros = (lambda p: "areas" not in p.parts, lambda p: "areas" in p.parts)
        for titulo, filtro in zip(ix["grupos"], filtros):
            s += [f"## {titulo}", "", ix["cab"], "|---|---|---|---|---|---|"]
            for pasta, por_idioma in feitos:
                if not filtro(pasta) or idioma not in por_idioma:
                    continue
                malha, res = por_idioma[idioma]
                ct = contagem(malha)
                rel = pasta.resolve().relative_to(RAIZ / "exemplos").as_posix()
                item, r = malha.config["analisar"][0], res[0]
                d = num(100 * (r["topo_agora"] - r["topo_antes"]), 1, idioma)
                s.append(f"| [{malha.config['titulo']}]({rel}/{T[idioma]['readme']}) | {ct['medidos']} | "
                         f"{ct['total']} | {ct['niveis']} | {extenso(malha.periodos[r['periodo']], idioma)}: "
                         f"{item['titulo']} ({ix['topo'].format(d=d)}) | {r['caminho'][-1]['nome']} |")
            s.append("")
        s += ix["fim"]
        (RAIZ / "exemplos" / ix["arquivo"]).write_text("\n".join(s), encoding="utf-8")


def exemplos() -> list[Path]:
    return sorted(p.parent for p in (RAIZ / "exemplos").rglob("malha.json"))


def main(args: list[str]) -> None:
    gerar_dados = "--gerar" in args
    pastas = exemplos() if "--todos" in args else [Path(a) for a in args if not a.startswith("--")]
    if not pastas:
        print(__doc__)
        return
    feitos = []
    for pasta in pastas:
        rodar(pasta, gerar_dados)
        por_idioma = {lingua: rodar(pasta, escrever=False, idioma=lingua) for lingua in idiomas(pasta)}
        feitos.append((pasta, por_idioma))
        malha, resultados = por_idioma["pt"]
        ct = contagem(malha)
        print(f"{malha.config['titulo']}: {ct['medidos']} indicadores medidos, {ct['total']} na malha, "
              f"{ct['niveis']} níveis ({' + '.join(str(x) for x in ct['por_nivel'])}); idiomas: {', '.join(por_idioma)}")
        for r in resultados:
            print(f"  {malha.periodos[r['periodo']]}: topo {pct(r['topo_antes'])} -> {pct(r['topo_agora'])}; "
                  f"rastreamento termina em {r['caminho'][-1]['nome']}")
    if "--todos" in args:
        escrever_indice(feitos)


if __name__ == "__main__":
    main(sys.argv[1:])

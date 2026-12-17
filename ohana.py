"""Indicadores da Metodologia Ohana.

Implementa a parte calculável da Metodologia Ohana. Fontes:

- Ohana Methodology Guide v1.0 (SANTOS, 2026, DOI 10.5281/zenodo.21331238),
  o guia oficial de implantação, disponível em ohanamethodology.org;
- artigo "Metodologia Ohana - Criando Equipes de Alta Performance", publicado
  em 2022 (DOI 10.29327/764906) e revisado em 2026 (DOI 10.29327/7887619).

O que o módulo cobre (seções do artigo revisado; do guia entre parênteses):

- tipos de indicador (situacional, numérico, percentual) com Valor Ótimo (VO)
  e Valor Péssimo (VP), seção 4.2;
- indicador macro pela Técnica de Cruzamento: valor, VO e VP são a média
  aritmética dos filhos, seção 4.2.3 (guia 4.4);
- cascata de atualização da pirâmide: dados base, indicadores específicos,
  indicadores macro, seção 4.3 (guia 5.1); valor não coletado fica ausente
  (None) e não é estimado (guia 5.3);
- as 4 técnicas de controle, seção 4.4: tendência (Eq. 1), taxa de
  atualização (Eq. 2), probabilidade (Eq. 3 a 6) e distanciamento (Eq. 7 a 12)
  (guia 6.1 a 6.4).

O que não está no artigo vem marcado como EXTENSÃO.
Os dados de exemplo (equipe_exemplo) são fictícios.

Uso:
    python ohana.py            # imprime o painel da equipe de exemplo e salva o gráfico
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from statistics import fmean
from typing import Callable, Iterable, Optional, Sequence

Valor = Optional[float]   # None = valor não coletado no período (guia 5.3)


def _validos(valores: Iterable[Valor]) -> list[float]:
    return [v for v in valores if v is not None]

TIPOS = ("situacional", "numerico", "percentual")
SEGMENTOS = ("Pessoas", "Equipes", "Atividades", "Projetos", "Produtos")


# ---------------------------------------------------------------------------
# Indicadores (seção 4.2)
# ---------------------------------------------------------------------------

@dataclass
class Indicador:
    """Indicador de Profundidade Específica, ou macro quando tem filhos.

    Específico: recebe valores (a série histórica, da mais antiga para a mais
    recente), vo e vp. Situacional guarda sim/não como 1/0. Valor não
    coletado entra como None e é ignorado nos cálculos (guia 5.3).
    Macro: use a função macro(); não tem valores, VO nem VP próprios.
    fonte, cadencia e responsavel são campos do Mapa da Cadeia (guia 7.1).
    """

    nome: str
    tipo: str = "numerico"
    vo: float | None = None
    vp: float | None = None
    valores: Sequence[Valor] = ()
    segmento: str | None = None
    filhos: list["Indicador"] = field(default_factory=list)
    fonte: str | None = None
    cadencia: str | None = None
    responsavel: str | None = None
    # Só para rastrear(): filhos de um macro_normalizado. Não entra nos cálculos.
    componentes: list["Indicador"] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        if self.filhos:
            self.tipo = "macro"
            tamanhos = {len(f.serie) for f in self.filhos}
            if len(tamanhos) != 1:
                raise ValueError(f"{self.nome}: filhos com séries de tamanhos diferentes")
            return
        if self.tipo not in TIPOS:
            raise ValueError(f"{self.nome}: tipo deve ser um de {TIPOS}")
        if self.vo is None or self.vp is None:
            raise ValueError(f"{self.nome}: indicador específico precisa de VO e VP")
        if self.vo == self.vp:
            raise ValueError(f"{self.nome}: VO e VP não podem ser iguais")
        if self.segmento is not None and self.segmento not in SEGMENTOS:
            raise ValueError(f"{self.nome}: segmento deve ser um de {SEGMENTOS}")
        self.valores = [None if v is None else float(v) for v in self.valores]
        self.vo, self.vp = float(self.vo), float(self.vp)
        if self.tipo == "situacional":
            if {self.vo, self.vp} != {0.0, 1.0}:
                raise ValueError(f"{self.nome}: situacional usa VO e VP 1 (sim) ou 0 (não)")
            if any(v not in (0.0, 1.0) for v in _validos(self.valores)):
                raise ValueError(f"{self.nome}: situacional só aceita 1 (sim) ou 0 (não)")
        if not _validos(self.valores):
            raise ValueError(f"{self.nome}: sem valores; o controle exige série histórica")

    # Técnica de Cruzamento (seção 4.2.3): tudo do macro é média dos filhos.
    # Num período em que um filho está ausente, a média usa os filhos presentes.
    @property
    def serie(self) -> list[Valor]:
        if not self.filhos:
            return list(self.valores)
        series = [f.serie for f in self.filhos]
        return [fmean(_validos(p)) if _validos(p) else None for p in zip(*series)]

    @property
    def maior_e_melhor(self) -> bool:
        return self.valor_otimo > self.valor_pessimo

    @property
    def valor_otimo(self) -> float:
        return fmean(f.valor_otimo for f in self.filhos) if self.filhos else self.vo

    @property
    def valor_pessimo(self) -> float:
        return fmean(f.valor_pessimo for f in self.filhos) if self.filhos else self.vp

    @property
    def valor_atual(self) -> float:
        """VA: o valor mais recente registrado (guia, glossário)."""
        return _validos(self.serie)[-1]

    @property
    def tendencia(self) -> float:
        return tendencia(self.serie)

    def probabilidade_melhora(self) -> float:
        return probabilidade_melhora(self.serie, self.maior_e_melhor)

    def distanciamento(self, valor: float | None = None) -> dict[str, float]:
        va = self.valor_atual if valor is None else valor
        return distanciamento(va, self.valor_otimo, self.valor_pessimo)


def macro(nome: str, filhos: Iterable[Indicador], segmento: str | None = None) -> Indicador:
    """Indicador de Profundidade Macro: fruto de um grupo de específicos (ou de outros macros)."""
    filhos = list(filhos)
    if len(filhos) < 2:
        raise ValueError("um macro é fruto de um grupo: precisa de 2 filhos ou mais")
    return Indicador(nome=nome, segmento=segmento, filhos=filhos)


def indicador_de_dados(nome: str, tipo: str, vo: float, vp: float,
                       dados: Sequence[Sequence[Valor]], segmento: str | None = None) -> Indicador:
    """Base da pirâmide (Figura 3): o indicador específico é a média, período a
    período, dos dados base que o Mapa da Cadeia de Indicadores liga a ele."""
    if len({len(d) for d in dados}) != 1:
        raise ValueError(f"{nome}: dados base com tamanhos diferentes")
    valores = [fmean(_validos(p)) if _validos(p) else None for p in zip(*dados)]
    return Indicador(nome, tipo, vo, vp, valores, segmento)


# ---------------------------------------------------------------------------
# Técnicas de Controle e Análise (seção 4.4)
# ---------------------------------------------------------------------------

def tendencia(valores: Sequence[float]) -> float:
    """Eq. 1: média aritmética do indicador no período analisado."""
    validos = _validos(valores)
    if not validos:
        raise ValueError("tendência exige ao menos uma observação")
    return fmean(validos)


def taxa_atualizacao(serie: Sequence[Valor], n_comparacao: int) -> dict[str, float]:
    """Eq. 2: Taxa de Atualização = período de comparação / período de análise.

    Como no guia (seção 6.2): o período de análise é a série inteira e o de
    comparação são as últimas n_comparacao medições (por exemplo, as
    semanas depois de uma ação). Devolve:

    - taxa: peso do período de comparação na análise (n_comparacao / n);
    - media_comparacao e tendencia (média da série inteira, Eq. 1);
    - efeito_pontos: media_comparacao - tendencia (leitura do guia);
    - efeito_percentual: media_comparacao / tendencia - 1 (razão das médias).

    Exemplo do guia: 6 semanas, ação nas 2 últimas: taxa 2/6 = 33%,
    média 69,5 contra tendência 67, efeito +2,5 pontos ou +3,7%.
    """
    n = len(serie)
    if not 0 < n_comparacao < n:
        raise ValueError("o período de comparação deve ser parte da série")
    media = tendencia(serie[-n_comparacao:])
    geral = tendencia(serie)
    if geral == 0:
        raise ValueError("tendência zero; a razão das médias não existe")
    return {"taxa": n_comparacao / n, "media_comparacao": media, "tendencia": geral,
            "efeito_pontos": media - geral, "efeito_percentual": media / geral - 1}


def probabilidade(m: int, n: int) -> float:
    """Eq. 3: P = m / n (casos favoráveis sobre casos possíveis, equiprováveis)."""
    if n <= 0 or not 0 <= m <= n:
        raise ValueError("exige n > 0 e 0 <= m <= n")
    return m / n


def probabilidade_historica(valores: Sequence[float],
                            evento: Callable[[float], bool] = bool) -> float:
    """Eq. 3 aplicada à série: m = observações em que o evento ocorreu,
    n = total de observações. Para situacional, o evento padrão é 'sim'."""
    validos = _validos(valores)
    return probabilidade(sum(1 for v in validos if evento(v)), len(validos))


def probabilidade_melhora(valores: Sequence[Valor], maior_e_melhor: bool = True) -> float:
    """Eq. 3 sobre as transições entre medições seguidas, como no guia (6.3):
    m = transições de melhora, n = total de transições. Valor repetido conta
    como transição sem melhora. Ex. do guia: 62, 65, 66, 70, 68, 71 dá 4/5."""
    v = _validos(valores)
    pares = list(zip(v, v[1:]))
    melhoras = sum(1 for a, b in pares if (b > a if maior_e_melhor else b < a))
    return probabilidade(melhoras, len(pares))


def complementar(p_a: float) -> float:
    """Eq. 4: P(A') = 1 - P(A)."""
    return 1 - p_a


def uniao(p_a: float, p_b: float, p_a_e_b: float) -> float:
    """Eq. 5: P(A ∪ B) = P(A) + P(B) - P(A ∩ B)."""
    return p_a + p_b - p_a_e_b


def intersecao(p_a: float, p_b_dado_a: float) -> float:
    """Eq. 6: P(A ∩ B) = P(A) × P(B|A)."""
    return p_a * p_b_dado_a


def condicional_historica(serie_a: Sequence[float], serie_b: Sequence[float],
                          evento_a: Callable[[float], bool] = bool,
                          evento_b: Callable[[float], bool] = bool) -> float:
    """P(B|A) contada na série: entre os períodos em que A ocorreu, em quantos B ocorreu."""
    if len(serie_a) != len(serie_b):
        raise ValueError("séries de tamanhos diferentes")
    com_a = [b for a, b in zip(serie_a, serie_b)
             if a is not None and b is not None and evento_a(a)]
    return probabilidade(sum(1 for b in com_a if evento_b(b)), len(com_a))


def distanciamento(va: float, vo: float, vp: float) -> dict[str, float]:
    """Eq. 7 a 12. Vale também quando menor é melhor (VO < VP).

    DOP = VO - VP     DVP = VA - VP     DVO = VO - VA
    DPP = DVP / DOP   DPO = DVO / DOP   DPPO = DPP / DPO

    DPP + DPO = 1 sempre. No VO, DPO = 0 e o DPPO é infinito.
    """
    dop = vo - vp
    if dop == 0:
        raise ValueError("VO e VP iguais: DOP = 0")
    dvp, dvo = va - vp, vo - va
    dpp, dpo = dvp / dop, dvo / dop
    dppo = math.inf if dpo == 0 else dpp / dpo
    return {"DOP": dop, "DVP": dvp, "DVO": dvo, "DPP": dpp, "DPO": dpo, "DPPO": dppo}


# ---------------------------------------------------------------------------
# EXTENSÃO (não está no artigo)
# ---------------------------------------------------------------------------

def macro_normalizado(nome: str, filhos: Iterable[Indicador],
                      segmento: str | None = None) -> Indicador:
    """EXTENSÃO, não está no artigo. Macro pela média do DPP de cada filho,
    período a período: 0 = péssimo, 1 = ótimo, para todo filho.

    Motivo: a média simples do artigo mistura escalas (falhas por mês com
    percentual) e sentidos (SLA, maior é melhor, com reabertos, menor é
    melhor). Nesses casos uma piora num filho pode aparecer como melhora no
    macro. O notebook mostra um exemplo."""
    filhos = list(filhos)
    if len(filhos) < 2:
        raise ValueError("um macro é fruto de um grupo: precisa de 2 filhos ou mais")
    dpps = [[None if v is None else distanciamento(v, f.valor_otimo, f.valor_pessimo)["DPP"]
             for v in f.serie] for f in filhos]
    ind = Indicador(nome, "percentual", 1.0, 0.0,
                    [fmean(_validos(p)) if _validos(p) else None for p in zip(*dpps)], segmento)
    ind.componentes = filhos
    return ind


def _dpp(ind: Indicador, valor: float) -> float:
    return distanciamento(valor, ind.valor_otimo, ind.valor_pessimo)["DPP"]


def contribuicoes(ind: Indicador, periodo: int, referencia: int | None = None) -> list[dict]:
    """EXTENSÃO. Quanto cada filho moveu o DPP do pai entre a referência
    (padrão: o período anterior) e o período analisado. Negativo = puxou para
    baixo. A soma das contribuições é a variação do DPP do pai.

    Filho de macro simples: (variação do valor do filho) / (n x DOP do pai).
    Filho de macro_normalizado: (variação do DPP do filho) / n.
    Filho sem valor em um dos 2 períodos fica de fora (guia 5.3)."""
    ref = periodo - 1 if referencia is None else referencia
    normalizado = bool(ind.componentes)
    filhos = ind.componentes or ind.filhos
    if not filhos:
        return []
    presentes = [f for f in filhos if f.serie[periodo] is not None and f.serie[ref] is not None]
    n = len(presentes)
    dop = ind.valor_otimo - ind.valor_pessimo
    linhas = []
    for f in presentes:
        antes, agora = f.serie[ref], f.serie[periodo]
        if normalizado:
            c = (_dpp(f, agora) - _dpp(f, antes)) / n
        else:
            c = (agora - antes) / (n * dop)
        linhas.append({"indicador": f, "nome": f.nome, "antes": antes, "agora": agora,
                       "dpp_antes": _dpp(f, antes), "dpp_agora": _dpp(f, agora),
                       "contribuicao": c})
    return sorted(linhas, key=lambda x: x["contribuicao"])


def impacto_no_topo(ind: Indicador, periodo: int, referencia: int | None = None) -> list[dict]:
    """EXTENSÃO. Para cada indicador sem filhos da malha, quantos pontos de
    DPP ele moveu no topo entre a referência e o período. Mostra de uma vez
    onde estão os itens pequenos que puxaram o indicador mais macro, mesmo
    quando são vários.

    A soma dá a variação do topo quando os mesmos indicadores têm valor nos
    2 períodos. Um indicador sem valor em um deles (guia 5.3), como o tempo
    de recuperação num mês sem incidente, fica de fora, e a soma se afasta
    da variação: o pai passou a ter outro conjunto de filhos."""
    ref = periodo - 1 if referencia is None else referencia
    saida = []

    def descer(no: Indicador, peso: float) -> None:
        filhos = no.componentes or no.filhos
        if not filhos:
            a, b = no.serie[ref], no.serie[periodo]
            if a is not None and b is not None:
                saida.append({"indicador": no, "nome": no.nome, "antes": a, "agora": b,
                              "impacto": (_dpp(no, b) - _dpp(no, a)) * peso})
            return
        presentes = [f for f in filhos if f.serie[periodo] is not None and f.serie[ref] is not None]
        dop = no.valor_otimo - no.valor_pessimo
        for f in presentes:
            fator = 1 if no.componentes else (f.valor_otimo - f.valor_pessimo) / dop
            descer(f, peso * fator / len(presentes))

    descer(ind, 1.0)
    return sorted(saida, key=lambda x: x["impacto"])


def rastrear(ind: Indicador, periodo: int, referencia: int | None = None) -> list[dict]:
    """EXTENSÃO. Desce a malha a partir de um macro até o indicador específico
    que mais puxou a queda, sempre pelo filho de contribuição mais negativa.
    Para quando chega a um indicador sem filhos ou quando nenhum filho piorou.

    Formaliza o uso que o guia (7.3 e 8.1) dá aos painéis: o Painel Macro como
    pauta e o Painel Específico como apoio à investigação. Cada passo traz as
    outras contribuições, para ver se havia mais de uma causa."""
    ref = periodo - 1 if referencia is None else referencia
    caminho = []
    atual = ind
    while True:
        linhas = contribuicoes(atual, periodo, ref)
        caminho.append({"indicador": atual, "nome": atual.nome,
                        "antes": atual.serie[ref], "agora": atual.serie[periodo],
                        "filhos": linhas})
        if not linhas or linhas[0]["contribuicao"] >= 0:
            return caminho
        atual = linhas[0]["indicador"]


# ---------------------------------------------------------------------------
# Exemplo fictício
# ---------------------------------------------------------------------------

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def equipe_exemplo() -> dict[str, Indicador]:
    """Equipe de suporte de TI fictícia, 12 meses. Em julho a equipe adota
    uma base de conhecimento (a ação que a taxa de atualização vai medir)."""
    sla_resposta = Indicador("SLA de 1ª resposta (%)", "percentual", 98, 80,
                             [86, 88, 87, 90, 89, 91, 92, 90, 93, 94, 93, 95], "Atividades")
    sla_solucao = Indicador("SLA de solução (%)", "percentual", 95, 70,
                            [78, 76, 80, 79, 82, 81, 84, 85, 83, 86, 88, 87], "Atividades")
    reabertos = Indicador("Chamados reabertos (%)", "percentual", 2, 15,
                          [9, 10, 8, 9, 7, 8, 6, 7, 6, 5, 6, 4], "Atividades")
    falhas = Indicador("Falhas em produção (por mês)", "numerico", 0, 10,
                       [6, 7, 5, 8, 6, 4, 5, 3, 4, 3, 2, 3], "Produtos")
    motivada = Indicador("Equipe motivada (pesquisa mensal)", "situacional", 1, 0,
                         [1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 1], "Equipes")
    return {
        "sla_resposta": sla_resposta,
        "sla_solucao": sla_solucao,
        "reabertos": reabertos,
        "falhas": falhas,
        "motivada": motivada,
        "cumprimento_sla": macro("Cumprimento de SLA (macro)", [sla_resposta, sla_solucao],
                                 "Atividades"),
    }


def _pct(x: float) -> str:
    if math.isinf(x):
        return "inf"
    return f"{x * 100:,.1f}%".replace(",", "X").replace(".", ",").replace("X", ".")


def _num(x: float) -> str:
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def painel(indicadores: dict[str, Indicador]) -> str:
    """Tabela com VA, tendência, VO, VP, DPP, DPO e DPPO de cada indicador."""
    linhas = [f"{'Indicador':36} {'VA':>7} {'Tend.':>7} {'VO':>7} {'VP':>7} "
              f"{'DPP':>7} {'DPO':>7} {'DPPO':>8}", "-" * 94]
    for ind in indicadores.values():
        d = ind.distanciamento()
        dppo = "inf" if math.isinf(d["DPPO"]) else _num(d["DPPO"])
        linhas.append(f"{ind.nome:36} {_num(ind.valor_atual):>7} {_num(ind.tendencia):>7} "
                      f"{_num(ind.valor_otimo):>7} {_num(ind.valor_pessimo):>7} "
                      f"{_pct(d['DPP']):>7} {_pct(d['DPO']):>7} {dppo:>8}")
    return "\n".join(linhas)


def grafico(indicadores: dict[str, Indicador], caminho: str = "ohana_painel.png",
            rotulos: Sequence[str] = MESES) -> None:
    """Um quadro por indicador: série, VO, VP e tendência. O título traz o DPP atual."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    azul, roxo, cinza, texto = "#2743C7", "#3B2A6E", "#8A8798", "#1B1830"
    itens = list(indicadores.values())
    colunas = 3
    linhas = math.ceil(len(itens) / colunas)
    fig, eixos = plt.subplots(linhas, colunas, figsize=(13, 3.6 * linhas), squeeze=False)
    fig.patch.set_facecolor("#F8F9FB")
    for ax, ind in zip(eixos.flat, itens):
        ax.set_facecolor("#F8F9FB")
        x = range(len(ind.serie))
        y = [math.nan if v is None else v for v in ind.serie]
        if ind.tipo == "situacional":
            ax.step(x, y, where="mid", color=azul, linewidth=2)
            ax.set_yticks([0, 1], ["não", "sim"])
            ax.set_ylim(-0.3, 1.3)
        else:
            ax.plot(x, y, color=azul, linewidth=2, marker="o", markersize=5)
        for valor, nome in ((ind.valor_otimo, "ótimo"), (ind.valor_pessimo, "péssimo")):
            ax.axhline(valor, color=cinza, linewidth=1, linestyle="--")
            ax.annotate(f"{nome} {_num(valor).rstrip('0').rstrip(',')}", (len(ind.serie) - 0.5, valor),
                        fontsize=8, color=texto, ha="right", va="bottom")
        ax.axhline(ind.tendencia, color=roxo, linewidth=1.5, linestyle=":")
        ax.annotate(f"tendência {_num(ind.tendencia)}", (0, ind.tendencia),
                    fontsize=8, color=texto, va="bottom",
                    bbox={"boxstyle": "round,pad=0.15", "fc": "#F8F9FB", "ec": "none"})
        if ind.tipo == "situacional":
            resumo = f"sim em {_pct(probabilidade_historica(ind.serie))} dos períodos"
        else:
            resumo = f"{_pct(ind.distanciamento()['DPP'])} do caminho do péssimo ao ótimo"
        ax.set_title(f"{ind.nome}\n{resumo}", fontsize=10, color=texto, loc="left")
        ax.set_xticks(list(x), list(rotulos)[:len(ind.serie)], fontsize=8)
        ax.tick_params(colors=texto, labelsize=8)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        ax.grid(axis="y", color="#E3E2EA", linewidth=0.6)
    for ax in list(eixos.flat)[len(itens):]:
        ax.set_visible(False)
    fig.suptitle("Metodologia Ohana: situação de cada indicador em dezembro (dados fictícios)",
                 fontsize=13, color=texto, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(caminho, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    equipe = equipe_exemplo()
    print(painel(equipe))
    t = taxa_atualizacao(equipe["sla_solucao"].serie, 6)
    print(f"\nSLA de solução, jul-dez contra o ano: taxa {_pct(t['taxa'])}, "
          f"efeito {_num(t['efeito_pontos'])} pontos ({_pct(t['efeito_percentual'])})")
    grafico(equipe, "ohana_painel.png")
    print("Gráfico salvo em ohana_painel.png")

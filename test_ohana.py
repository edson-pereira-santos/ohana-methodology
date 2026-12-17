"""Testes simples dos cálculos da Metodologia Ohana.

Rodar:  python -m pytest      (ou, sem pytest:  python test_ohana.py)
"""

import math

import ohana as oh


def perto(a, b, tol=1e-9):
    return abs(a - b) <= tol


# Eq. 1
def test_tendencia_e_a_media():
    assert oh.tendencia([2, 4, 6]) == 4


# Eq. 2: peso do período de comparação, efeito em pontos e em %
def test_taxa_atualizacao():
    t = oh.taxa_atualizacao([100, 100, 130, 130], 2)
    assert t["taxa"] == 0.5 and t["tendencia"] == 115
    assert t["efeito_pontos"] == 15 and perto(t["efeito_percentual"], 15 / 115)


# Eq. 3 a 6
def test_probabilidade_classica():
    assert oh.probabilidade(3, 12) == 0.25


def test_complementar_uniao_intersecao():
    p_a, p_b = 0.5, 0.4
    p_ab = oh.intersecao(p_a, 0.6)            # P(A) x P(B|A)
    assert perto(p_ab, 0.3)
    assert perto(oh.uniao(p_a, p_b, p_ab), 0.6)
    assert perto(oh.complementar(0.25), 0.75)


def test_probabilidade_e_condicional_historicas():
    a = [1, 1, 0, 1, 0, 1]
    b = [1, 0, 0, 1, 1, 1]
    assert perto(oh.probabilidade_historica(a), 4 / 6)
    assert perto(oh.condicional_historica(a, b), 3 / 4)   # entre os 4 meses com A, 3 com B


# Eq. 7 a 12
def test_distanciamento_maior_e_melhor():
    d = oh.distanciamento(va=90, vo=100, vp=80)
    assert d["DOP"] == 20 and d["DVP"] == 10 and d["DVO"] == 10
    assert perto(d["DPP"], 0.5) and perto(d["DPO"], 0.5)
    assert perto(d["DPPO"], 1.0)                          # ponto médio: DPPO = 1


def test_distanciamento_menor_e_melhor():
    d = oh.distanciamento(va=4, vo=2, vp=15)              # reabertos: menos é melhor
    assert perto(d["DPP"], 11 / 13)
    assert perto(d["DPP"] + d["DPO"], 1.0)


def test_dppo_infinito_no_otimo():
    assert math.isinf(oh.distanciamento(va=100, vo=100, vp=80)["DPPO"])


# Técnica de Cruzamento (seção 4.2.3)
def test_macro_e_media_dos_filhos():
    a = oh.Indicador("A", "percentual", 100, 80, [90, 92])
    b = oh.Indicador("B", "percentual", 90, 60, [70, 80])
    m = oh.macro("M", [a, b])
    assert m.serie == [80, 86]
    assert m.valor_otimo == 95 and m.valor_pessimo == 70
    assert m.tipo == "macro"


def test_macro_de_macros():
    a = oh.Indicador("A", "numerico", 10, 0, [4])
    b = oh.Indicador("B", "numerico", 10, 0, [6])
    c = oh.Indicador("C", "numerico", 10, 0, [8])
    topo = oh.macro("Topo", [oh.macro("AB", [a, b]), c])
    assert topo.serie == [6.5]


def test_dados_base_viram_indicador():
    ind = oh.indicador_de_dados("I", "numerico", 10, 0, [[2, 4], [4, 8]])
    assert ind.serie == [3, 6]


# Validações
def test_situacional_so_aceita_sim_ou_nao():
    try:
        oh.Indicador("S", "situacional", 1, 0, [1, 0.5])
    except ValueError:
        return
    raise AssertionError("deveria recusar 0,5")


def test_macro_precisa_de_dois_filhos():
    a = oh.Indicador("A", "numerico", 10, 0, [4])
    try:
        oh.macro("M", [a])
    except ValueError:
        return
    raise AssertionError("macro com 1 filho não é macro")


# EXTENSÃO
def test_macro_normalizado_nao_inverte_sentido():
    sla = oh.Indicador("SLA", "percentual", 95, 70, [85, 85])
    reab = oh.Indicador("Reabertos", "percentual", 2, 15, [4, 14])   # piora forte
    assert oh.macro("artigo", [sla, reab]).serie[1] > oh.macro("artigo", [sla, reab]).serie[0]
    norm = oh.macro_normalizado("norm", [sla, reab]).serie
    assert norm[1] < norm[0]


def test_exemplo_reproduz_o_readme():
    eq = oh.equipe_exemplo()
    assert perto(eq["cumprimento_sla"].distanciamento()["DPP"], 16 / 21.5)
    t = oh.taxa_atualizacao(eq["sla_solucao"].serie, 6)
    assert round(t["efeito_pontos"], 2) == 3.08


# Exemplo resolvido do guia (Ohana Methodology Guide v1.0, seção 6)
GUIA = [62, 65, 66, 70, 68, 71]   # chamados respondidos no prazo (%), VP 50, VO 95


def test_guia_tendencia():
    assert perto(oh.tendencia(GUIA), 67)


def test_guia_taxa_atualizacao():
    t = oh.taxa_atualizacao(GUIA, 2)
    assert perto(t["taxa"], 2 / 6)
    assert perto(t["media_comparacao"], 69.5) and perto(t["efeito_pontos"], 2.5)
    assert round(t["efeito_percentual"], 3) == 0.037


def test_guia_probabilidade_de_melhora():
    p = oh.probabilidade_melhora(GUIA)
    assert perto(p, 0.8) and perto(oh.complementar(p), 0.2)


def test_guia_distanciamento():
    d = oh.Indicador("No prazo", "percentual", 95, 50, GUIA).distanciamento()
    assert d["DOP"] == 45 and d["DVP"] == 21 and d["DVO"] == 24
    assert round(d["DPP"], 3) == 0.467 and round(d["DPO"], 3) == 0.533
    assert round(d["DPPO"], 2) == 0.88


# Valor ausente (guia 5.3): registrado como None, nunca estimado
def test_valor_ausente_e_ignorado():
    ind = oh.Indicador("X", "numerico", 10, 0, [2, None, 4, None])
    assert ind.tendencia == 3 and ind.valor_atual == 4
    outro = oh.Indicador("Y", "numerico", 10, 0, [6, 6, None, 8])
    assert oh.macro("M", [ind, outro]).serie == [4, 6, 4, 8]


def test_melhora_quando_menor_e_melhor():
    reab = oh.Indicador("Reabertos", "percentual", 2, 15, [9, 8, 8, 6])
    assert perto(reab.probabilidade_melhora(), 2 / 3)


# EXTENSÃO: rastreamento
def test_contribuicoes_somam_a_variacao_do_pai():
    a = oh.Indicador("A", "numerico", 0, 10, [2, 6])      # menor é melhor, piorou
    b = oh.Indicador("B", "percentual", 100, 0, [80, 90])  # maior é melhor, melhorou
    pai = oh.macro_normalizado("Pai", [a, b])
    c = oh.contribuicoes(pai, 1)
    assert c[0]["nome"] == "A" and perto(c[0]["contribuicao"], -0.2)
    assert perto(sum(x["contribuicao"] for x in c), pai.serie[1] - pai.serie[0])
    simples = oh.macro("S", [oh.Indicador("X", "numerico", 10, 0, [5, 3]),
                             oh.Indicador("Y", "numerico", 10, 0, [5, 7])])
    assert perto(sum(x["contribuicao"] for x in oh.contribuicoes(simples, 1)), 0)


# EXTENSÃO: exemplos montados por ohana_malha.py a partir de malha.json e dados/
def _malha(pasta):
    import ohana_malha as om
    config, tabelas = om.carregar(pasta)
    return om, om.montar(config, tabelas)


def test_rastrear_acha_a_tarefa_travada_de_setembro():
    om, m = _malha("exemplos/02-malha-completa")
    assert [len(c) for c in om.niveis(m.topo)] == [1, 2, 4, 8, 32, 24]
    caminho = oh.rastrear(m.topo, m.indice("set"))
    assert [p["nome"] for p in caminho][1:4] == ["Qualidade da entrega", "Fluxo", "Lead time"]
    assert caminho[-1]["nome"].startswith("Lead time / Projeto C / Pessoa")
    origem = om.linhas_base(m, caminho[-1]["nome"], m.indice("set"))[-1]
    assert origem["responsavel"] == "Pessoa 07" and origem["lead_time_dias"] == 24.0


def test_impacto_no_topo_outubro_e_do_projeto_c():
    _, m = _malha("exemplos/02-malha-completa")
    out = m.indice("out")
    imp = oh.impacto_no_topo(m.topo, out)
    assert all("Projeto C" in x["nome"] for x in imp[:5])
    variacao = m.topo.serie[out] - m.topo.serie[out - 1]
    assert abs(sum(x["impacto"] for x in imp) - variacao) < 0.01


def test_cada_exemplo_chega_ao_problema_escondido():
    """Cada malha.json diz onde o rastreamento de cada mês analisado deve chegar."""
    import ohana_malha as om
    pastas = om.exemplos()
    assert len(pastas) == 8
    for pasta in pastas:
        config, tabelas = om.carregar(pasta)
        m = om.montar(config, tabelas)
        for item in config["analisar"]:
            p = m.indice(item["periodo"])
            fim = oh.rastrear(m.topo, p)[-1]["nome"]
            assert item["espera_chegar_em"] in fim, (pasta.name, item["periodo"], fim)
            # a soma dos impactos fecha com a variação do topo quando nenhum
            # indicador da ponta ganha ou perde valor entre os 2 meses
            folhas = [i for nivel in om.niveis(m.topo) for i in nivel if not (i.componentes or i.filhos)]
            if all((f.serie[p] is None) == (f.serie[p - 1] is None) for f in folhas):
                imp = oh.impacto_no_topo(m.topo, p)
                assert abs(sum(x["impacto"] for x in imp) - (m.topo.serie[p] - m.topo.serie[p - 1])) < 1e-9


def test_calculos_do_motor():
    import ohana_malha as om
    linhas = [{"v": 2, "b": 1, "q": 4}, {"v": 4, "b": 0, "q": 4}]
    assert om._agregar({"calculo": "media", "campo": "v"}, linhas) == 3
    assert om._agregar({"calculo": "percentual", "campo": "b"}, linhas) == 50
    assert om._agregar({"calculo": "todos", "campo": "b"}, linhas) == 0
    assert om._agregar({"calculo": "contagem"}, []) == 0                  # sem linha: zero eventos
    assert om._agregar({"calculo": "media", "campo": "v"}, []) is None    # sem linha: ausente (guia 5.3)
    assert om._agregar({"calculo": "razao", "campo": "v", "campo_base": "q"}, linhas) == 75
    assert om._agregar({"calculo": "soma", "campo": "v", "fator": -1, "mais": 100}, linhas) == 94


if __name__ == "__main__":
    testes = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in testes:
        t()
    print(f"{len(testes)} testes ok")

"""Dados fictícios de gestão de equipes: 4 áreas, 8 gestores e 56 pessoas,
12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- maio: o Gestor 05, do Comercial, assume uma meta extra e cancela as
  conversas 1:1 com as 7 pessoas da equipe dele, até agosto;
- junho: o clima da equipe dele cai;
- julho: as faltas da equipe sobem;
- agosto: 2 pessoas da equipe pedem demissão e as metas da equipe caem.
  O gestor volta a fazer 1:1 em setembro.
"""

import random

SEMENTE = 31
AREAS = {"Operações": [1, 2], "Comercial": [5, 6], "Financeiro": [3, 4], "Tecnologia": [7, 8]}
POR_GESTOR = 7
GESTOR = "Gestor 05"
MAI, JUN, JUL, AGO = 4, 5, 6, 7


def marcas(rnd, n, p, ruido=0.015):
    """n valores 0/1 com proporção p (mais um ruído pequeno), em ordem aleatória."""
    k = max(0, min(n, round(n * (p + rnd.gauss(0, ruido)))))
    v = [1] * k + [0] * (n - k)
    rnd.shuffle(v)
    return v


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    colaboradores, entregas, avaliacoes = [], [], []
    saiu = set()
    for m in range(12):
        for area, gestores in AREAS.items():
            for g in gestores:
                gestor = f"Gestor {g:02d}"
                alvo = gestor == GESTOR
                sem_1a1 = alvo and MAI <= m <= AGO
                p_clima = 0.40 if alvo and m in (JUN, JUL) else 0.55 if alvo and m == AGO else 0.82
                p_meta = 0.55 if alvo and m == AGO else 0.85
                pessoas = [f"Pessoa {g:02d}{i + 1}" for i in range(POR_GESTOR)]
                ativos = [p for p in pessoas if p not in saiu]
                clima = marcas(rnd, len(ativos), p_clima, 0.03)
                meta = marcas(rnd, len(ativos), p_meta, 0.03)
                for i, pessoa in enumerate(ativos):
                    faltas = 1 if rnd.random() < 0.3 else 0
                    if alvo and m in (JUL, AGO) and i < 3:
                        faltas += 2
                    demissao = 1 if alvo and m == AGO and i in (5, 6) else 0
                    colaboradores.append({
                        "mes": m + 1, "pessoa": pessoa, "area": area, "gestor": gestor,
                        "teve_1a1": 0 if sem_1a1 else 1, "clima_favoravel": clima[i],
                        "dias_ausente": faltas, "dias_uteis": 21, "meta_cumprida": meta[i],
                        "horas_treino": round(max(0, rnd.gauss(5, 1.2)), 1), "pediu_demissao": demissao})
                    if demissao:
                        saiu.add(pessoa)
            for e, r in enumerate(marcas(rnd, 80, 0.06, 0.004)):
                entregas.append({"mes": m + 1, "entrega": f"E-{area[:3]}-{m + 1:02d}-{e + 1:02d}",
                                 "area": area, "retrabalho": r})
            for a, s in enumerate(marcas(rnd, 60, 0.85, 0.008)):
                avaliacoes.append({"mes": m + 1, "avaliacao": f"A-{area[:3]}-{m + 1:02d}-{a + 1:02d}",
                                   "area": area, "satisfeito": s})
    return {"colaboradores": colaboradores, "entregas": entregas, "avaliacoes": avaliacoes}

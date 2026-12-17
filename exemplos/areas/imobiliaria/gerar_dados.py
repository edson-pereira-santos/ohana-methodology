"""Dados fictícios de uma imobiliária de locação: 3 unidades, 9 corretores e
uma carteira de 300 imóveis administrados, 12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- março: o Corretor 05, da Zona Norte, publica 4 dos 6 imóveis novos do mês
  sem fotos e com a ficha incompleta. As visitas desses imóveis já rendem menos;
- abril: os anúncios fracos trazem visitas que não viram proposta, e os
  imóveis da Zona Norte ficam vagos por mais tempo. Sobe a vacância, e os
  proprietários reclamam;
- maio: os anúncios são refeitos e a unidade se recupera aos poucos.
"""

import math
import random

SEMENTE = 23
UNIDADES = {"Centro": [1, 2, 3], "Zona Norte": [4, 5, 6], "Zona Sul": [7, 8, 9]}
MAR, ABR = 2, 3
CORRETOR = "Corretor 05"


def marcas(rnd, n, p, ruido=0.015):
    """n valores 0/1 com proporção p (mais um ruído pequeno), em ordem aleatória."""
    k = max(0, min(n, round(n * (p + rnd.gauss(0, ruido)))))
    v = [1] * k + [0] * (n - k)
    rnd.shuffle(v)
    return v


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    anuncios, visitas, carteira, manutencoes, pesquisas = [], [], [], [], []
    for m in range(12):
        for unidade, nums in UNIDADES.items():
            efeito = unidade == "Zona Norte" and m == ABR
            for n in nums:
                corretor = f"Corretor {n:02d}"
                fraco = corretor == CORRETOR and m == MAR
                for a in range(6):
                    imovel = f"IM-{unidade[:1]}{n}-{m + 1:02d}{a + 1}"
                    anuncios.append({"mes": m + 1, "imovel": imovel, "unidade": unidade, "corretor": corretor,
                                     "ficha_completa": 0 if fraco and a < 4 else 1,
                                     "dias_para_publicar": round(rnd.lognormvariate(math.log(3.0), 0.3), 1)})
                qtd = 30
                p_prop = 0.07 if (efeito and n == 5) or fraco else 0.10 if efeito else 0.16
                for v, prop in enumerate(marcas(rnd, qtd, p_prop, 0.01)):
                    visitas.append({"mes": m + 1, "visita": f"V-{n}-{m + 1:02d}-{v + 1:02d}", "unidade": unidade,
                                    "corretor": corretor, "virou_proposta": prop})
            vagos = marcas(rnd, 100, 0.13 if efeito else 0.05, 0.008)
            atraso = marcas(rnd, 100, 0.04, 0.008)
            for i in range(100):
                carteira.append({"mes": m + 1, "imovel": f"ADM-{unidade[:1]}{i + 1:03d}", "unidade": unidade,
                                 "vago": vagos[i], "aluguel_atrasado": 0 if vagos[i] else atraso[i]})
            for o, ok in enumerate(marcas(rnd, 25, 0.86, 0.02)):
                manutencoes.append({"mes": m + 1, "ordem": f"OS-{unidade[:1]}-{m + 1:02d}-{o + 1:02d}",
                                    "unidade": unidade, "no_prazo": ok,
                                    "dias_para_resolver": round(rnd.lognormvariate(math.log(3.0 if ok else 9.0), 0.25), 1)})
            for q, ok in enumerate(marcas(rnd, 30, 0.68 if efeito else 0.86, 0.02)):
                pesquisas.append({"mes": m + 1, "resposta": f"P-{unidade[:1]}-{m + 1:02d}-{q + 1:02d}",
                                  "unidade": unidade, "satisfeito": ok})
    return {"anuncios": anuncios, "visitas": visitas, "carteira": carteira,
            "manutencoes": manutencoes, "pesquisas": pesquisas}

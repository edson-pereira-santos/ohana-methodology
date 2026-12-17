"""Dados fictícios de um time comercial acompanhado no CRM: 3 regiões e 9
vendedores, cerca de 540 leads por mês, 12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- abril: o Vendedor 07, da Região Sul, herda a carteira de um colega que
  saiu. Ocupado com os clientes herdados, ele passa a responder os leads
  novos em quase 2 dias, em vez de 2 horas;
- maio: os leads dele que esfriaram não viram oportunidade, e o funil da
  Região Sul afina;
- junho: sem oportunidades novas, a Região Sul fica longe da meta e dá
  mais desconto para fechar o que tem.
"""

import math
import random

SEMENTE = 61
REGIOES = {"Região Norte": [1, 2, 3], "Região Sul": [4, 5, 6, 7], "Região Centro": [8, 9]}
ABR, MAI, JUN = 3, 4, 5
VENDEDOR = "Vendedor 07"


def marcas(rnd, n, p, ruido=0.015):
    """n valores 0/1 com proporção p (mais um ruído pequeno), em ordem aleatória."""
    k = max(0, min(n, round(n * (p + rnd.gauss(0, ruido)))))
    v = [1] * k + [0] * (n - k)
    rnd.shuffle(v)
    return v


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    leads, oportunidades, metas = [], [], []
    for m in range(12):
        for regiao, nums in REGIOES.items():
            sul = regiao == "Região Sul"
            for n in nums:
                vendedor = f"Vendedor {n:02d}"
                alvo = vendedor == VENDEDOR
                lento = alvo and m == ABR
                p_op = 0.10 if alvo and m == MAI else 0.28
                viram = marcas(rnd, 60, p_op, 0.01)
                for k in range(60):
                    leads.append({"mes": m + 1, "lead": f"L-{n}-{m + 1:02d}-{k + 1:02d}", "regiao": regiao,
                                  "vendedor": vendedor,
                                  "horas_1o_contato": round(rnd.lognormvariate(math.log(40 if lento else 2), 0.2), 1),
                                  "virou_oportunidade": viram[k]})
                fraco = sul and m == JUN
                ganhas = marcas(rnd, 16, 0.18 if fraco and alvo else 0.27, 0.0)
                for k in range(16):
                    oportunidades.append({
                        "mes": m + 1, "oportunidade": f"O-{n}-{m + 1:02d}-{k + 1:02d}", "regiao": regiao,
                        "vendedor": vendedor, "ganha": ganhas[k],
                        "ciclo_dias": round(rnd.lognormvariate(math.log(40), 0.1)),
                        "desconto_pct": (d := round(max(0, rnd.gauss(14 if fraco else 6, 1.0)), 1)),
                        "desconto_ate_10": int(d <= 10)})
                meta = 100_000
                realizado = meta * (0.68 if fraco and alvo else 0.85 if fraco else rnd.gauss(0.97, 0.02))
                metas.append({"mes": m + 1, "regiao": regiao, "vendedor": vendedor,
                              "meta": meta, "realizado": round(realizado), "bateu_90": int(realizado >= 0.9 * meta)})
    return {"leads": leads, "oportunidades": oportunidades, "metas": metas}

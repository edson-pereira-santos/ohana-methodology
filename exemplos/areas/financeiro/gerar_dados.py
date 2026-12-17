"""Dados fictícios de um departamento financeiro: 3 filiais e 6 analistas,
12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- julho: o Analista 04, da Filial Sul, sai de férias sem cobertura. A
  conciliação bancária da filial fica parada no mês, e um pagamento a
  fornecedor sai em duplicidade sem ninguém notar;
- agosto: o fechamento da Filial Sul leva o dobro de dias, porque a
  conciliação precisa ser refeita, e o pagamento duplicado estoura o
  orçamento do mês.
"""

import math
import random

SEMENTE = 53
FILIAIS = {"Filial Norte": [1, 2], "Filial Sul": [3, 4], "Filial Leste": [5, 6]}
JUL, AGO = 6, 7
ANALISTA = "Analista 04"


def marcas(rnd, n, p, ruido=0.015):
    """n valores 0/1 com proporção p (mais um ruído pequeno), em ordem aleatória."""
    k = max(0, min(n, round(n * (p + rnd.gauss(0, ruido)))))
    v = [1] * k + [0] * (n - k)
    rnd.shuffle(v)
    return v


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    titulos, notas, pagamentos, conciliacoes, fechamentos = [], [], [], [], []
    for m in range(12):
        for filial, nums in FILIAIS.items():
            sul = filial == "Filial Sul"
            vencidos = marcas(rnd, 60, 0.04, 0.004)
            for k in range(60):
                titulos.append({"mes": m + 1, "titulo": f"R-{filial[7:9]}-{m + 1:02d}-{k + 1:02d}", "filial": filial,
                                "vencido_30d": vencidos[k],
                                "dias_para_receber": round(rnd.lognormvariate(math.log(35), 0.08))})
            for n in nums:
                analista = f"Analista {n:02d}"
                ferias = analista == ANALISTA and m == JUL
                erros = marcas(rnd, 40, 0.01, 0.003)
                for k in range(40):
                    notas.append({"mes": m + 1, "nota": f"NF-{n}-{m + 1:02d}-{k + 1:02d}", "filial": filial,
                                  "analista": analista, "sem_erro": 1 - erros[k],
                                  "emitida_no_prazo": int(rnd.random() < 0.97)})
                no_prazo = marcas(rnd, 30, 0.97, 0.004)
                for k in range(30):
                    pagamentos.append({"mes": m + 1, "pagamento": f"PG-{n}-{m + 1:02d}-{k + 1:02d}",
                                       "filial": filial, "analista": analista, "pago_no_prazo": no_prazo[k],
                                       "duplicado": 1 if ferias and k == 7 else 0})
                conciliacoes.append({"mes": m + 1, "filial": filial, "analista": analista,
                                     "conciliacao_em_dia": 0 if ferias else 1})
            fechamentos.append({"mes": m + 1, "filial": filial,
                                "dias_uteis_fechamento": 9 if sul and m == AGO else rnd.choice([4, 4, 5]),
                                "desvio_orcamento_pct": 12.0 if sul and m == AGO else round(abs(rnd.gauss(3, 0.8)), 1)})
    return {"titulos": titulos, "notas": notas, "pagamentos": pagamentos,
            "conciliacoes": conciliacoes, "fechamentos": fechamentos}

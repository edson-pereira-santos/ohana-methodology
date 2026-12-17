"""Dados fictícios de um callcenter: 15 atendentes em 3 turnos, cerca de 650
ligações por mês, 12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- maio: a empresa lança uma oferta nova. O Atendente 12, do turno da noite,
  entrou em abril e não fez o treinamento da oferta. As ligações dele sobre
  a oferta demoram mais, não se resolvem e o cliente liga de novo;
- junho: as rechamadas voltam para a fila da noite, que não dá conta. Sobe o
  abandono, cai o nível de serviço e cai a satisfação no turno;
- julho: o atendente faz o treinamento e o turno se normaliza.
"""

import math
import random

SEMENTE = 11
TURNOS = {"Manhã": range(1, 6), "Tarde": range(6, 11), "Noite": range(11, 16)}
ASSUNTOS = ["Fatura", "Suporte", "Cancelamento", "Oferta nova"]
MAI, JUN = 4, 5
NOVATO = "Atendente 12"


def marcas(rnd, n, p, ruido=0.015):
    """n valores 0/1 com proporção p (mais um ruído pequeno), em ordem aleatória."""
    k = max(0, min(n, round(n * (p + rnd.gauss(0, ruido)))))
    v = [1] * k + [0] * (n - k)
    rnd.shuffle(v)
    return v


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    ligacoes, escala, monitorias = [], [], []
    for m in range(12):
        k = 0
        for turno, nums in TURNOS.items():
            pressao = turno == "Noite" and m == JUN
            # ligações abandonadas na fila do turno
            for _ in range(rnd.randint(5, 9) + (28 if pressao else 0)):
                k += 1
                ligacoes.append({"mes": m + 1, "ligacao": f"L-{m + 1:02d}-{k:04d}", "turno": turno,
                                 "atendente": "", "assunto": rnd.choice(ASSUNTOS), "abandonada": 1,
                                 "atendida_20s": 0, "duracao_min": "", "resolvida": "", "rechamou_7d": "",
                                 "satisfeito": ""})
            for n in nums:
                atendente = f"Atendente {n:02d}"
                problema = atendente == NOVATO and m == MAI
                qtd = 40 + (8 if pressao else 0)
                assuntos = [rnd.choice(ASSUNTOS) if m < MAI else rnd.choices(ASSUNTOS, [3, 3, 1, 3])[0]
                            for _ in range(qtd)]
                dificeis = [problema and a == "Oferta nova" for a in assuntos]
                res = marcas(rnd, qtd, 0.82)
                sat = marcas(rnd, qtd, 0.62 if pressao else 0.88)
                vinte = marcas(rnd, qtd, 0.55 if pressao else 0.78)
                for i in range(qtd):
                    k += 1
                    resolvida = 0 if dificeis[i] and rnd.random() < 0.85 else res[i]
                    ligacoes.append({
                        "mes": m + 1, "ligacao": f"L-{m + 1:02d}-{k:04d}", "turno": turno,
                        "atendente": atendente, "assunto": assuntos[i], "abandonada": 0,
                        "atendida_20s": vinte[i],
                        "duracao_min": round(rnd.lognormvariate(math.log(14 if dificeis[i] else 6), 0.2), 1),
                        "resolvida": resolvida,
                        "rechamou_7d": int(rnd.random() < (0.04 if resolvida else 0.5)),
                        "satisfeito": 0 if dificeis[i] and rnd.random() < 0.6 else sat[i]})
                escala.append({"mes": m + 1, "turno": turno, "atendente": atendente,
                               "aderencia_pct": round(min(100, rnd.gauss(94, 2)), 1)})
                monitorias.append({"mes": m + 1, "turno": turno, "atendente": atendente,
                                   "aprovada": 0 if problema else 1})
    return {"ligacoes": ligacoes, "escala": escala, "monitorias": monitorias}

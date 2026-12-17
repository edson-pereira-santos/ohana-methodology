"""Dados fictícios de projetos com equipes remotas: 4 projetos, 12 pessoas
em fusos diferentes, 12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- março: a Pessoa 07, a única do Projeto Beta que conhece a integração de
  pagamentos, passa a trabalhar num fuso 5 horas à frente. Ela para de
  escrever a atualização assíncrona do dia, e os bloqueios que só ela
  resolve passam a esperar mais de um dia;
- abril: o Projeto Beta perde marcos, as entregas voltam da revisão e a
  equipe faz mais reuniões para compensar;
- maio: a equipe combina 2 horas de sobreposição diária e o projeto volta
  ao normal.
"""

import math
import random

SEMENTE = 41
PROJETOS = {"Projeto Alfa": [1, 2, 3], "Projeto Beta": [4, 5, 6, 7], "Projeto Gama": [8, 9, 10],
            "Projeto Delta": [11, 12, 1]}
MAR, ABR = 2, 3
PESSOA = "Pessoa 07"


def marcas(rnd, n, p, ruido=0.015):
    """n valores 0/1 com proporção p (mais um ruído pequeno), em ordem aleatória."""
    k = max(0, min(n, round(n * (p + rnd.gauss(0, ruido)))))
    v = [1] * k + [0] * (n - k)
    rnd.shuffle(v)
    return v


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    bloqueios, atualizacoes, marcos, entregas, pulso = [], [], [], [], []
    for m in range(12):
        for proj, nums in PROJETOS.items():
            beta = proj == "Projeto Beta"
            efeito = beta and m == ABR
            pessoas = [f"Pessoa {n:02d}" for n in nums]
            for pessoa in pessoas:
                ausente = pessoa == PESSOA and m == MAR
                atualizacoes.append({"mes": m + 1, "projeto": proj, "pessoa": pessoa,
                                     "atualizou_todo_dia": 0 if ausente else 1})
                for b in range(4):
                    lento = pessoa == PESSOA and m == MAR
                    bloqueios.append({
                        "mes": m + 1, "bloqueio": f"B-{proj[8:11]}-{m + 1:02d}-{pessoa[-2:]}{b + 1}",
                        "projeto": proj, "resolvido_por": pessoa,
                        "horas_para_resposta": round(rnd.lognormvariate(math.log(28 if lento else 3), 0.2), 1)})
                pulso.append({"mes": m + 1, "projeto": proj, "pessoa": pessoa,
                              "bem_estar": 0 if efeito and rnd.random() < 0.5 else int(rnd.random() < 0.92),
                              "horas_reuniao_semana": round(rnd.gauss(9 if efeito else 4.5, 0.4), 1)})
            no_prazo = marcas(rnd, 10, 0.4 if efeito else 0.9, 0.0)
            for k in range(10):
                marcos.append({"mes": m + 1, "marco": f"M-{proj[8:11]}-{m + 1:02d}-{k + 1:02d}", "projeto": proj,
                               "no_prazo": no_prazo[k],
                               "atraso_dias": 0 if no_prazo[k] else rnd.randint(2, 4) + (5 if efeito else 0)})
            aceitas = marcas(rnd, 12, 0.55 if efeito else 0.88, 0.0)
            for k in range(12):
                entregas.append({"mes": m + 1, "entrega": f"E-{proj[8:11]}-{m + 1:02d}-{k + 1:02d}", "projeto": proj,
                                 "aceita_na_1a_revisao": aceitas[k],
                                 "bugs_na_homologacao": rnd.choice([0, 0, 1, 1, 2]) + (2 if efeito else 0)})
    return {"bloqueios": bloqueios, "atualizacoes": atualizacoes, "marcos": marcos,
            "entregas": entregas, "pulso": pulso}

"""Dados fictícios da malha completa: equipe de software com 10 pessoas,
4 projetos e 100 tarefas por mês, 12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- setembro: uma tarefa da Pessoa 07 no Projeto C trava 24 dias, e 10 tarefas
  de colegas que dependem dela esperam junto. O Projeto C faz menos deploys;
- outubro: o Projeto C solta tudo de uma vez, com pressa. Deploys falham,
  tarefas saem sem revisão de código, um incidente derruba o sistema por 9
  horas e os chamados dobram;
- novembro: a equipe volta ao normal.
"""

import math
import random

SEMENTE = 2026
PROJETOS = ["Projeto A", "Projeto B", "Projeto C", "Projeto D"]
PESSOAS = {  # pessoa -> projetos em que trabalha (o primeiro é o principal)
    "Pessoa 01": ["Projeto A"], "Pessoa 02": ["Projeto A"], "Pessoa 03": ["Projeto A", "Projeto B"],
    "Pessoa 04": ["Projeto B"], "Pessoa 05": ["Projeto B"], "Pessoa 06": ["Projeto C"],
    "Pessoa 07": ["Projeto C"], "Pessoa 08": ["Projeto C"], "Pessoa 09": ["Projeto D"],
    "Pessoa 10": ["Projeto D", "Projeto C"],
}
TAREFAS_POR_PESSOA = 10
SET, OUT = 8, 9   # índices de setembro e outubro


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    tarefas, deploys, incidentes, chamados = [], [], [], []
    for m in range(12):
        cont = {p: 0 for p in PROJETOS}
        for pessoa, projs in PESSOAS.items():
            divisao = [TAREFAS_POR_PESSOA] if len(projs) == 1 else [6, 4]
            for proj, n in zip(projs, divisao):
                for _ in range(n):
                    cont[proj] += 1
                    tarefas.append({
                        "mes": m + 1, "tarefa": f"{proj[-1]}-{m + 1:02d}-{cont[proj]:03d}",
                        "projeto": proj, "responsavel": pessoa,
                        "lead_time_dias": round(rnd.lognormvariate(math.log(3.0), 0.35), 1),
                        "revisada": 1 if rnd.random() < 0.999 else 0, "depende_de": ""})
        for proj in PROJETOS:
            n_dep = rnd.randint(9, 11)
            falhas_p = 0.07
            if proj == "Projeto C" and m == SET:
                n_dep = 6
            if proj == "Projeto C" and m == OUT:
                n_dep, falhas_p = 6, 0.5
            for k in range(n_dep):
                deploys.append({"mes": m + 1, "deploy": f"{proj[-1]}-{m + 1:02d}-D{k + 1:02d}",
                                "projeto": proj, "falhou": 1 if rnd.random() < falhas_p else 0})
            horas = []
            if rnd.random() < 0.35:
                horas.append(round(rnd.lognormvariate(math.log(1.2), 0.25), 1))
            if proj == "Projeto C" and m == OUT:
                horas = [9.0]
            for k, h in enumerate(horas):
                incidentes.append({"mes": m + 1, "incidente": f"{proj[-1]}-{m + 1:02d}-I{k + 1}",
                                   "projeto": proj, "horas_para_recuperar": h})
            n_ch, p_sla, p_sat = rnd.randint(40, 50), 0.94, 0.88
            if proj == "Projeto C" and m == OUT:
                n_ch, p_sla, p_sat = 90, 0.72, 0.66
            for k in range(n_ch):
                chamados.append({"mes": m + 1, "chamado": f"{proj[-1]}-{m + 1:02d}-C{k + 1:02d}",
                                 "projeto": proj, "sla_cumprido": 1 if rnd.random() < p_sla else 0,
                                 "satisfeito": 1 if rnd.random() < p_sat else 0})

    # setembro: uma tarefa da Pessoa 07 trava e 10 tarefas do Projeto C esperam por ela
    c_set = [t for t in tarefas if t["mes"] == SET + 1 and t["projeto"] == "Projeto C"]
    trava = next(t for t in c_set if t["responsavel"] == "Pessoa 07")
    trava["lead_time_dias"] = 24.0
    esperam = [t for t in c_set if t["responsavel"] in ("Pessoa 06", "Pessoa 08")]
    for t in esperam[::2][:10]:
        t["depende_de"] = trava["tarefa"]
        t["lead_time_dias"] = round(t["lead_time_dias"] + 18, 1)
    # outubro: pressa para soltar o atrasado, 4 tarefas saem sem revisão
    c_out = [t for t in tarefas if t["mes"] == OUT + 1 and t["projeto"] == "Projeto C"
             and t["responsavel"] in ("Pessoa 07", "Pessoa 08")]
    for t in c_out[::4][:4]:
        t["revisada"] = 0
    return {"tarefas": tarefas, "deploys": deploys, "incidentes": incidentes, "chamados": chamados}

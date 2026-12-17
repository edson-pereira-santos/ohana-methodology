"""Dados fictícios da malha pequena: uma equipe de 4 pessoas cuidando de um
produto, 32 tarefas por mês, 12 meses. Semente fixa; nada é real.

A história embutida nos dados:
- junho: a pessoa que revisa o código sai de férias sem substituto e 3
  tarefas vão para produção sem revisão;
- julho: 3 dos 9 deploys falham, um incidente deixa o sistema 6 horas fora
  e a satisfação dos clientes cai;
- agosto: a revisão volta e a equipe se recupera.
"""

import math
import random

SEMENTE = 7
PESSOAS = ["Pessoa 01", "Pessoa 02", "Pessoa 03", "Pessoa 04"]
JUN, JUL = 5, 6


def gerar(semente: int = SEMENTE) -> dict[str, list[dict]]:
    rnd = random.Random(semente)
    tarefas, deploys, incidentes, chamados = [], [], [], []
    for m in range(12):
        k = 0
        for pessoa in PESSOAS:
            for _ in range(8):
                k += 1
                tarefas.append({"mes": m + 1, "tarefa": f"T-{m + 1:02d}-{k:02d}", "responsavel": pessoa,
                                "lead_time_dias": round(rnd.lognormvariate(math.log(2.8), 0.3), 1),
                                "revisada": 1})
        n_dep, p_falha = rnd.randint(9, 11), 0.05
        if m == JUL:
            n_dep, p_falha = 9, None
        for d in range(n_dep):
            falhou = (1 if d in (1, 4, 7) else 0) if p_falha is None else int(rnd.random() < p_falha)
            deploys.append({"mes": m + 1, "deploy": f"D-{m + 1:02d}-{d + 1:02d}", "falhou": falhou})
        horas = [round(rnd.lognormvariate(math.log(1.0), 0.25), 1)] if rnd.random() < 0.3 else []
        if m == JUL:
            horas = [6.0]
        for i, h in enumerate(horas):
            incidentes.append({"mes": m + 1, "incidente": f"I-{m + 1:02d}-{i + 1}", "horas_para_recuperar": h})
        n_ch, p_sla, p_sat = rnd.randint(55, 65), 0.93, 0.87
        if m == JUL:
            n_ch, p_sla, p_sat = 85, 0.84, 0.74
        for c in range(n_ch):
            chamados.append({"mes": m + 1, "chamado": f"C-{m + 1:02d}-{c + 1:02d}",
                             "sla_cumprido": int(rnd.random() < p_sla), "satisfeito": int(rnd.random() < p_sat)})
    # junho: 3 tarefas sobem sem revisão
    jun = [t for t in tarefas if t["mes"] == JUN + 1]
    for t in jun[2::9][:3]:
        t["revisada"] = 0
    return {"tarefas": tarefas, "deploys": deploys, "incidentes": incidentes, "chamados": chamados}

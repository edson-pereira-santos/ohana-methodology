# Malha completa: equipe de software com 4 projetos

[Todos os exemplos](../README.md) · [English version](README.en.md)

Exemplo para empresa de médio a grande porte. Uma equipe de software com 10 pessoas, 4 projetos e 100 tarefas por mês, acompanhada por 8 indicadores de mercado (métricas DORA, ISO/IEC 25010 e ITIL) que se abrem por projeto e, no caso de lead time e revisão de código, por pessoa. A malha chega até a operação: abaixo do último nível estão as tarefas, os deploys, os incidentes e os chamados. É isso que permite achar um problema pequeno só pelos indicadores.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles e as 56 aberturas abaixo (por projeto e responsável), são 71 indicadores em 6 níveis (1 + 2 + 4 + 8 + 32 + 24). Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada projeto ou responsável.

```
Qualidade geral
├── Qualidade da entrega
│   ├── Fluxo
│   │   ├── Frequência de deploy (por projeto)
│   │   └── Lead time (por projeto e responsável)
│   └── Produto
│       ├── Taxa de falha de mudanças (por projeto)
│       └── Revisão de código (sim/não; por projeto e responsável)
└── Qualidade do serviço
    ├── Estabilidade
    │   ├── Disponibilidade (por projeto)
    │   └── Tempo de recuperação (por projeto)
    └── Atendimento
        ├── SLA cumprido (por projeto)
        └── Satisfação do cliente (por projeto)
```

| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |
|---|---|---|---|---|---|
| Frequência de deploy | numérico | 2,5 | 0,5 | deploys por semana | `deploys`: número de linhas, vezes 0,2308 |
| Lead time | numérico | 2 | 8 | dias por tarefa | `tarefas`: média de `lead_time_dias` |
| Taxa de falha de mudanças | percentual | 5 | 30 | % dos deploys | `deploys`: % das linhas com `falhou` = 1 |
| Revisão de código | sim/não | sim | não | todas as tarefas revisadas? | `tarefas`: 1 (sim) se todas as linhas têm `revisada` = 1, senão 0 (não) |
| Disponibilidade | percentual | 99,9 | 99 | % do mês no ar | `incidentes`: soma de `horas_para_recuperar`, vezes -0,1389 mais 100,0 |
| Tempo de recuperação | numérico | 1 | 12 | horas por incidente | `incidentes`: média de `horas_para_recuperar` |
| SLA cumprido | percentual | 95 | 80 | % dos chamados | `chamados`: % das linhas com `sla_cumprido` = 1 |
| Satisfação do cliente | percentual | 90 | 70 | % de notas 4 ou 5 | `chamados`: % das linhas com `satisfeito` = 1 |

Dados base em `dados/`:

- `tarefas.csv`: 1.200 linhas. Uma linha por tarefa: projeto, responsável, lead time, se passou por revisão de código e de qual tarefa dependia.
- `deploys.csv`: 484 linhas. Uma linha por deploy, com 1 se falhou em produção.
- `incidentes.csv`: 18 linhas. Uma linha por incidente, com as horas até recuperar.
- `chamados.csv`: 2.219 linhas. Uma linha por chamado de cliente: SLA cumprido e satisfação (nota 4 ou 5).

## Painel macro

![Painel macro](painel.png)

## Setembro: uma tarefa travada

Uma tarefa da Pessoa 07 no Projeto C trava por 24 dias, e 10 tarefas de colegas que dependem dela esperam junto. No topo, a queda fica dentro da variação normal do ano: quem olha só a Qualidade geral não vê nada. Dois níveis abaixo, o Fluxo já caiu.

**Qualidade geral** foi de 93,0% em agosto para 91,6% em setembro (variação de -1,4 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Qualidade geral: DPP 93,0% para 91,6%
2. Qualidade da entrega: DPP 90,0% para 86,6%
3. Fluxo: DPP 89,6% para 71,6%
4. Lead time: DPP 80,1% para 61,4%
5. Lead time / Projeto C: DPP 78,3% para 0,8%
6. Lead time / Projeto C / Pessoa 08: DPP 77,8% para -75,5%

![Rastreamento de setembro](rastreamento_set.png)

Os dados base por trás do último indicador do caminho, em setembro:

| mes | tarefa | projeto | responsavel | lead_time_dias | revisada | depende_de |
|---|---|---|---|---|---|---|
| 9 | C-09-023 | Projeto C | Pessoa 08 | 23.0 | 1 | C-09-011 |
| 9 | C-09-021 | Projeto C | Pessoa 08 | 22.7 | 1 | C-09-011 |
| 9 | C-09-029 | Projeto C | Pessoa 08 | 21.7 | 1 | C-09-011 |
| 9 | C-09-011 | Projeto C | Pessoa 07 | 24.0 | 1 | - |

Os indicadores da ponta que mais tiraram de Qualidade geral em setembro (`impacto_no_topo`, em pontos de DPP):

- Taxa de falha de mudanças / Projeto C: -2,08
- Frequência de deploy / Projeto C: -1,80
- Lead time / Projeto C / Pessoa 08: -1,20
- Satisfação do cliente / Projeto A: -1,18
- Lead time / Projeto C / Pessoa 06: -1,11

![Impacto no topo em setembro](impacto_set.png)

## Outubro: a consequência

O Projeto C solta o atraso de uma vez, com pressa: deploys falham, 4 tarefas saem sem revisão de código, um incidente deixa o sistema 9 horas fora e os chamados dobram. Agora a queda chega ao topo.

**Qualidade geral** foi de 91,6% em setembro para 70,2% em outubro (variação de -21,4 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Qualidade geral: DPP 91,6% para 70,2%
2. Qualidade do serviço: DPP 96,6% para 57,2%
3. Estabilidade: DPP 99,1% para 51,8%
4. Tempo de recuperação: DPP 99,4% para 27,3%
5. Tempo de recuperação / Projeto C: DPP 100,9% para 27,3%

![Rastreamento de outubro](rastreamento_out.png)

Os dados base por trás do último indicador do caminho, em outubro:

| mes | incidente | projeto | horas_para_recuperar |
|---|---|---|---|
| 10 | C-10-I1 | Projeto C | 9.0 |

Os indicadores da ponta que mais tiraram de Qualidade geral em outubro (`impacto_no_topo`, em pontos de DPP):

- Tempo de recuperação / Projeto C: -9,20
- SLA cumprido / Projeto C: -5,33
- Disponibilidade / Projeto C: -3,91
- Satisfação do cliente / Projeto C: -2,14
- Taxa de falha de mudanças / Projeto C: -2,08

![Impacto no topo em outubro](impacto_out.png)

## Como ler

Em setembro, o caminho termina numa pessoa, mas ela não é a origem: é onde o atraso aparece. As 3 tarefas mais lentas dela dependem da mesma tarefa, e o campo `depende_de` leva à tarefa travada da Pessoa 07. Foram 6 leituras de indicador e uma consulta à lista de tarefas, sem reunião.

Em outubro, o `rastrear` segue um caminho só (Qualidade do serviço). O `impacto_no_topo` mostra todos os indicadores da ponta de uma vez, e os que mais puxaram são do mesmo projeto: o que parece problema de serviço em outubro começou como atraso de entrega em setembro.

Cuidado com taxas de poucos eventos: com 6 deploys no mês, uma falha já vira 17% de taxa de falha. Antes de agir sobre uma taxa, veja quantos eventos estão por trás dela.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/02-malha-completa --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/02-malha-completa           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

# CRM comercial

[Todos os exemplos](../../README.md) · [English version](README.en.md)

Um time comercial com 3 regiões e 9 vendedores, acompanhado no CRM. A malha junta a geração de demanda (tempo até o primeiro contato, leads que viram oportunidade) e o fechamento (taxa de ganho, ciclo de venda, desconto, meta atingida), e se abre por região e, onde o número é de cada pessoa, por vendedor.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles e as 60 aberturas abaixo (por região e vendedor), são 75 indicadores em 6 níveis (1 + 2 + 4 + 8 + 24 + 36). Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada região ou vendedor.

```
Desempenho comercial
├── Geração de demanda
│   ├── Velocidade
│   │   ├── Tempo até o primeiro contato (por região e vendedor)
│   │   └── Ciclo de venda (por região)
│   └── Funil
│       ├── Leads que viram oportunidade (por região e vendedor)
│       └── Taxa de ganho (por região e vendedor)
└── Resultado
    ├── Receita
    │   ├── Meta atingida (por região e vendedor)
    │   └── Vendedores na meta (sim/não; por região)
    └── Margem
        ├── Desconto médio (por região)
        └── Ganhas com desconto até 10% (por região)
```

| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |
|---|---|---|---|---|---|
| Tempo até o primeiro contato | numérico | 1 | 24 | horas | `leads`: média de `horas_1o_contato` |
| Ciclo de venda | numérico | 30 | 90 | dias | `oportunidades`: média de `ciclo_dias` |
| Leads que viram oportunidade | percentual | 35 | 10 | % dos leads | `leads`: % das linhas com `virou_oportunidade` = 1 |
| Taxa de ganho | percentual | 35 | 10 | % das oportunidades | `oportunidades`: % das linhas com `ganha` = 1 |
| Meta atingida | percentual | 100 | 70 | % da meta em reais | `metas`: soma de `realizado` / soma de `meta`, em % |
| Vendedores na meta | sim/não | sim | não | todos com 90% da meta ou mais? | `metas`: 1 (sim) se todas as linhas têm `bateu_90` = 1, senão 0 (não) |
| Desconto médio | numérico | 5 | 20 | % do preço de tabela | `oportunidades`: média de `desconto_pct` |
| Ganhas com desconto até 10% | percentual | 100 | 50 | % das ganhas | `oportunidades`: % das linhas com `desconto_ate_10` = 1, só linhas com `ganha` = 1 |

Dados base em `dados/`:

- `leads.csv`: 6.480 linhas. Uma linha por lead recebido: região, vendedor, horas até o primeiro contato e se virou oportunidade.
- `oportunidades.csv`: 1.728 linhas. Uma linha por oportunidade encerrada no mês: se foi ganha, ciclo de venda em dias e desconto dado.
- `metas.csv`: 108 linhas. Uma linha por vendedor por mês: meta e realizado, em reais, e se chegou a 90% da meta.

## Painel macro

![Painel macro](painel.png)

## Abril: leads esperando

O Vendedor 07, da Região Sul, herda a carteira de um colega que saiu. Ocupado com os clientes herdados, ele passa a responder os leads novos em quase 2 dias, em vez de 2 horas. As vendas do mês ainda saem.

**Desempenho comercial** foi de 86,9% em março para 84,6% em abril (variação de -2,2 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Desempenho comercial: DPP 86,9% para 84,6%
2. Geração de demanda: DPP 78,3% para 74,3%
3. Velocidade: DPP 89,3% para 82,4%
4. Tempo até o primeiro contato: DPP 95,3% para 81,9%
5. Tempo até o primeiro contato / Região Sul: DPP 95,3% para 54,6%
6. Tempo até o primeiro contato / Região Sul / Vendedor 07: DPP 95,3% para -68,5%

![Rastreamento de abril](rastreamento_abr.png)

Os dados base por trás do último indicador do caminho, em abril:

| mes | lead | regiao | vendedor | horas_1o_contato | virou_oportunidade |
|---|---|---|---|---|---|
| 4 | L-7-04-35 | Região Sul | Vendedor 07 | 59.1 | 0 |
| 4 | L-7-04-59 | Região Sul | Vendedor 07 | 58.7 | 0 |
| 4 | L-7-04-22 | Região Sul | Vendedor 07 | 55.9 | 0 |

Os indicadores da ponta que mais tiraram de Desempenho comercial em abril (`impacto_no_topo`, em pontos de DPP):

- Tempo até o primeiro contato / Região Sul / Vendedor 07: -1,71
- Leads que viram oportunidade / Região Norte / Vendedor 01: -0,19
- Leads que viram oportunidade / Região Centro / Vendedor 08: -0,14
- Desconto médio / Região Centro: -0,13
- Desconto médio / Região Sul: -0,10

![Impacto no topo em abril](impacto_abr.png)

## Junho: a meta da Região Sul

Em maio, os leads que esfriaram não viram oportunidade. Em junho, sem oportunidades novas, a Região Sul fica longe da meta e dá mais desconto para fechar o que tem.

**Desempenho comercial** foi de 86,3% em maio para 69,5% em junho (variação de -16,9 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Desempenho comercial: DPP 86,3% para 69,5%
2. Resultado: DPP 96,3% para 62,1%
3. Margem: DPP 97,0% para 54,8%
4. Ganhas com desconto até 10%: DPP 100,0% para 33,3%
5. Ganhas com desconto até 10% / Região Sul: DPP 100,0% para -100,0%

![Rastreamento de junho](rastreamento_jun.png)

Os dados base por trás do último indicador do caminho, em junho:

| mes | oportunidade | regiao | vendedor | ganha | ciclo_dias | desconto_pct | desconto_ate_10 |
|---|---|---|---|---|---|---|---|
| 6 | O-4-06-02 | Região Sul | Vendedor 04 | 1 | 44 | 13.5 | 0 |
| 6 | O-4-06-05 | Região Sul | Vendedor 04 | 1 | 50 | 14.0 | 0 |
| 6 | O-4-06-06 | Região Sul | Vendedor 04 | 1 | 38 | 13.7 | 0 |

Os indicadores da ponta que mais tiraram de Desempenho comercial em junho (`impacto_no_topo`, em pontos de DPP):

- Ganhas com desconto até 10% / Região Sul: -8,33
- Vendedores na meta / Região Sul: -4,17
- Desconto médio / Região Sul: -2,30
- Meta atingida / Região Sul / Vendedor 07: -1,03
- Meta atingida / Região Sul / Vendedor 05: -0,51

![Impacto no topo em junho](impacto_jun.png)

## Como ler

Em abril, a receita está normal e o relatório de vendas não mostra nada. O tempo até o primeiro contato de 1 vendedor em 9 é o sinal, e a malha o encontra.

Maio e junho mostram o caminho do efeito: primeiro o funil afina, depois a meta e a margem caem. Quem age em abril, redistribuindo a carteira herdada, evita junho.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/areas/crm-comercial --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/areas/crm-comercial           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

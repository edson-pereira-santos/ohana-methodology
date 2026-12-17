# Malha pequena: uma equipe, um produto, 4 níveis

[Todos os exemplos](../README.md) · [English version](README.en.md)

Exemplo para empresa pequena ou para começar. Uma equipe de 4 pessoas cuida de um produto e acompanha 8 indicadores de mercado (métricas DORA, ISO/IEC 25010 e ITIL) organizados em 4 níveis: 1 indicador geral, 2 de qualidade, 4 grupos e os 8 indicadores. São 15 indicadores, calculados todo mês a partir de 4 tabelas de dados base.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles, são 15 indicadores em 4 níveis (1 + 2 + 4 + 8).

```
Qualidade geral
├── Qualidade da entrega
│   ├── Fluxo
│   │   ├── Frequência de deploy
│   │   └── Lead time
│   └── Produto
│       ├── Taxa de falha de mudanças
│       └── Revisão de código (sim/não)
└── Qualidade do serviço
    ├── Estabilidade
    │   ├── Disponibilidade
    │   └── Tempo de recuperação
    └── Atendimento
        ├── SLA cumprido
        └── Satisfação do cliente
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

- `tarefas.csv`: 384 linhas. Uma linha por tarefa: responsável, lead time e se passou por revisão de código.
- `deploys.csv`: 119 linhas. Uma linha por deploy, com 1 se falhou em produção.
- `incidentes.csv`: 3 linhas. Uma linha por incidente, com as horas até recuperar.
- `chamados.csv`: 734 linhas. Uma linha por chamado de cliente: SLA cumprido e satisfação (nota 4 ou 5).

## Painel macro

![Painel macro](painel.png)

## Junho: uma resposta sim/não vira não

A pessoa que revisa o código sai de férias sem substituto e 3 das 32 tarefas do mês vão para produção sem revisão. Os outros indicadores ficam perto do normal.

**Qualidade geral** foi de 95,7% em maio para 83,7% em junho (variação de -12,0 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Qualidade geral: DPP 95,7% para 83,7%
2. Qualidade da entrega: DPP 85,4% para 71,9%
3. Produto: DPP 87,8% para 60,0%
4. Revisão de código: DPP 100,0% para 0,0%

![Rastreamento de junho](rastreamento_jun.png)

Os dados base por trás do último indicador do caminho, em junho:

| mes | tarefa | responsavel | lead_time_dias | revisada |
|---|---|---|---|---|
| 6 | T-06-03 | Pessoa 01 | 2.6 | 0 |
| 6 | T-06-12 | Pessoa 02 | 2.7 | 0 |
| 6 | T-06-21 | Pessoa 03 | 3.4 | 0 |

Os indicadores da ponta que mais tiraram de Qualidade geral em junho (`impacto_no_topo`, em pontos de DPP):

- Revisão de código: -12,50
- SLA cumprido: -3,56
- Satisfação do cliente: -1,66
- Frequência de deploy: 0,00
- Disponibilidade: 0,00

![Impacto no topo em junho](impacto_jun.png)

## Julho: a consequência

As tarefas sem revisão chegam aos clientes: 3 dos 9 deploys falham, um incidente deixa o sistema 6 horas fora e a satisfação cai.

**Qualidade geral** foi de 83,7% em junho para 48,7% em julho (variação de -35,0 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Qualidade geral: DPP 83,7% para 48,7%
2. Qualidade do serviço: DPP 95,5% para 35,7%
3. Estabilidade: DPP 111,1% para 36,5%
4. Disponibilidade: DPP 111,1% para 18,5%

![Rastreamento de julho](rastreamento_jul.png)

Os dados base por trás do último indicador do caminho, em julho:

| mes | incidente | horas_para_recuperar |
|---|---|---|
| 7 | I-07-1 | 6.0 |

Os indicadores da ponta que mais tiraram de Qualidade geral em julho (`impacto_no_topo`, em pontos de DPP):

- Disponibilidade: -23,15
- Taxa de falha de mudanças: -16,67
- Satisfação do cliente: -10,86
- Lead time: -0,92
- SLA cumprido: -0,40

![Impacto no topo em julho](impacto_jul.png)

## Como ler

Numa malha de 8 indicadores, cada um pesa 1/8 do topo. Por isso um único sim/não que vira não já aparece no indicador geral, e o `rastrear` chega a ele em 3 passos.

Junho avisa julho: a revisão de código é um indicador de causa, e a taxa de falha, a disponibilidade e a satisfação são de efeito. Quem age em junho evita julho.

O limite da malha pequena: o caminho termina no indicador, não em quem ou onde. Aqui os dados base ainda resolvem, porque a equipe é uma só e a tabela de tarefas mostra quem subiu sem revisão. Com mais equipes e projetos, a malha precisa se abrir até a operação, como na [malha completa](../02-malha-completa/README.md).

Em julho, o tempo de recuperação fica fora do `rastrear`: junho não teve incidente, então não há valor com que comparar (o guia manda registrar como ausente, não estimar). O incidente de 6 horas aparece pela disponibilidade.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/01-malha-pequena --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/01-malha-pequena           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

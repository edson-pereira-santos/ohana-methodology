# Financeiro

[Todos os exemplos](../../README.md) · [English version](README.en.md)

Um departamento financeiro com 3 filiais e 6 analistas. A malha junta o lado das receitas (inadimplência, prazo de recebimento, notas fiscais) e o das despesas e do controle (pagamentos no prazo, conciliação bancária, fechamento, desvio do orçamento), e se abre por filial e, onde o trabalho é de cada pessoa, por analista.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles e as 42 aberturas abaixo (por filial e analista), são 57 indicadores em 6 níveis (1 + 2 + 4 + 8 + 24 + 18). Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada filial ou analista.

```
Saúde financeira da operação
├── Receitas
│   ├── Cobrança
│   │   ├── Inadimplência (por filial)
│   │   └── Prazo médio de recebimento (por filial)
│   └── Faturamento
│       ├── Notas sem erro (por filial e analista)
│       └── Notas no prazo (por filial)
└── Despesas e controle
    ├── Pagamentos
    │   ├── Pagamentos no prazo (por filial e analista)
    │   └── Conciliação bancária em dia (sim/não; por filial e analista)
    └── Controle
        ├── Prazo de fechamento (por filial)
        └── Desvio do orçamento (por filial)
```

| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |
|---|---|---|---|---|---|
| Inadimplência | percentual | 2 | 10 | % dos títulos vencidos há mais de 30 dias | `titulos`: % das linhas com `vencido_30d` = 1 |
| Prazo médio de recebimento | numérico | 30 | 60 | dias | `titulos`: média de `dias_para_receber` |
| Notas sem erro | percentual | 99,5 | 95 | % das notas | `notas`: % das linhas com `sem_erro` = 1 |
| Notas no prazo | percentual | 99 | 90 | % das notas | `notas`: % das linhas com `emitida_no_prazo` = 1 |
| Pagamentos no prazo | percentual | 99 | 90 | % dos pagamentos | `pagamentos`: % das linhas com `pago_no_prazo` = 1 |
| Conciliação bancária em dia | sim/não | sim | não | em dia todos os dias do mês? | `conciliacoes`: 1 (sim) se todas as linhas têm `conciliacao_em_dia` = 1, senão 0 (não) |
| Prazo de fechamento | numérico | 3 | 10 | dias úteis | `fechamentos`: média de `dias_uteis_fechamento` |
| Desvio do orçamento | percentual | 2 | 15 | % do previsto | `fechamentos`: média de `desvio_orcamento_pct` |

Dados base em `dados/`:

- `titulos.csv`: 2.160 linhas. Uma linha por título a receber: se venceu há mais de 30 dias e em quantos dias foi recebido.
- `notas.csv`: 2.880 linhas. Uma linha por nota fiscal emitida: analista, se saiu sem erro e se saiu no prazo.
- `pagamentos.csv`: 2.160 linhas. Uma linha por pagamento a fornecedor: analista, se foi pago no prazo e se saiu em duplicidade.
- `conciliacoes.csv`: 72 linhas. Uma linha por analista por mês: a conciliação bancária ficou em dia todos os dias?
- `fechamentos.csv`: 36 linhas. Uma linha por filial por mês: dias úteis até fechar o mês e desvio do realizado contra o orçamento, em %.

## Painel macro

![Painel macro](painel.png)

## Julho: uma conciliação parada

O Analista 04, da Filial Sul, sai de férias sem cobertura. A conciliação bancária da filial fica parada no mês, e um pagamento a fornecedor sai em duplicidade sem ninguém notar. Todos os pagamentos saem no prazo.

**Saúde financeira da operação** foi de 85,2% em junho para 85,2% em julho (variação de 0,0 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Saúde financeira da operação: DPP 85,2% para 85,2%
2. Despesas e controle: DPP 86,2% para 82,7%
3. Pagamentos: DPP 87,0% para 78,7%
4. Conciliação bancária em dia: DPP 100,0% para 83,3%
5. Conciliação bancária em dia / Filial Sul: DPP 100,0% para 50,0%
6. Conciliação bancária em dia / Filial Sul / Analista 04: DPP 100,0% para 0,0%

![Rastreamento de julho](rastreamento_jul.png)

Os dados base por trás do último indicador do caminho, em julho:

| mes | filial | analista | conciliacao_em_dia |
|---|---|---|---|
| 7 | Filial Sul | Analista 04 | 0 |

Os indicadores da ponta que mais tiraram de Saúde financeira da operação em julho (`impacto_no_topo`, em pontos de DPP):

- Conciliação bancária em dia / Filial Sul / Analista 04: -2,08
- Notas sem erro / Filial Leste / Analista 05: -1,16
- Prazo de fechamento / Filial Leste: -0,60
- Notas no prazo / Filial Sul: -0,58
- Prazo médio de recebimento / Filial Sul: -0,03

![Impacto no topo em julho](impacto_jul.png)

## Agosto: o fechamento da Filial Sul

O fechamento da Filial Sul leva mais que o dobro de dias, porque a conciliação precisa ser refeita, e o pagamento duplicado estoura o orçamento do mês.

**Saúde financeira da operação** foi de 85,2% em julho para 78,6% em agosto (variação de -6,6 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Saúde financeira da operação: DPP 85,2% para 78,6%
2. Despesas e controle: DPP 82,7% para 74,0%
3. Controle: DPP 86,8% para 61,1%
4. Prazo de fechamento: DPP 81,0% para 52,4%
5. Prazo de fechamento / Filial Sul: DPP 85,7% para 14,3%

![Rastreamento de agosto](rastreamento_ago.png)

Os dados base por trás do último indicador do caminho, em agosto:

| mes | filial | dias_uteis_fechamento | desvio_orcamento_pct |
|---|---|---|---|
| 8 | Filial Sul | 9 | 12.0 |

Os indicadores da ponta que mais tiraram de Saúde financeira da operação em agosto (`impacto_no_topo`, em pontos de DPP):

- Prazo de fechamento / Filial Sul: -2,98
- Desvio do orçamento / Filial Sul: -2,79
- Notas sem erro / Filial Norte / Analista 01: -1,16
- Notas no prazo / Filial Norte: -1,16
- Inadimplência / Filial Leste: -0,87

![Impacto no topo em agosto](impacto_ago.png)

## Como ler

Em julho, o indicador que o diretor financeiro mais olha, pagamentos no prazo, está perfeito. O sim/não da conciliação é o único sinal, e ele aponta a filial e o analista. Uma consulta à tabela de pagamentos do analista no mês acha o pagamento em duplicidade (PG-4-07-08), que poderia ter sido estornado ainda em julho.

Em agosto, o custo aparece no fechamento e no orçamento. Quem olha só agosto procura o erro no fechamento; o caminho de julho mostra que ele começou na conciliação parada.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/areas/financeiro --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/areas/financeiro           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

# Gestão de equipes: performance (RH)

[Todos os exemplos](../../README.md) · [English version](README.en.md)

Uma empresa com 4 áreas, 8 gestores e 56 pessoas. A malha junta indicadores de pessoas (conversas 1:1, clima, faltas, pedidos de demissão) e de performance (metas, treinamento, retrabalho, avaliação do cliente interno), e se abre por área e por gestor. Indicadores de pessoas são sensíveis: aqui eles param no gestor, nunca chegam ao nome de quem respondeu a pesquisa.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles e as 64 aberturas abaixo (por área e gestor), são 79 indicadores em 6 níveis (1 + 2 + 4 + 8 + 32 + 32). Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada área ou gestor.

```
Saúde e performance das equipes
├── Pessoas
│   ├── Engajamento
│   │   ├── Conversas 1:1 em dia (sim/não; por área e gestor)
│   │   └── Clima favorável (por área e gestor)
│   └── Permanência
│       ├── Absenteísmo (por área e gestor)
│       └── Pedidos de demissão (por área)
└── Performance
    ├── Resultado
    │   ├── Metas cumpridas (por área e gestor)
    │   └── Horas de treinamento (por área)
    └── Qualidade
        ├── Retrabalho (por área)
        └── Avaliação do cliente interno (por área)
```

| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |
|---|---|---|---|---|---|
| Conversas 1:1 em dia | sim/não | sim | não | todos da equipe tiveram 1:1 no mês? | `colaboradores`: 1 (sim) se todas as linhas têm `teve_1a1` = 1, senão 0 (não) |
| Clima favorável | percentual | 85 | 55 | % de respostas favoráveis | `colaboradores`: % das linhas com `clima_favoravel` = 1 |
| Absenteísmo | percentual | 1,5 | 6 | % dos dias úteis | `colaboradores`: soma de `dias_ausente` / soma de `dias_uteis`, em % |
| Pedidos de demissão | numérico | 0 | 3 | pessoas no mês | `colaboradores`: número de linhas, só linhas com `pediu_demissao` = 1 |
| Metas cumpridas | percentual | 90 | 60 | % das pessoas | `colaboradores`: % das linhas com `meta_cumprida` = 1 |
| Horas de treinamento | numérico | 8 | 0 | horas por pessoa no mês | `colaboradores`: média de `horas_treino` |
| Retrabalho | percentual | 3 | 15 | % das entregas | `entregas`: % das linhas com `retrabalho` = 1 |
| Avaliação do cliente interno | percentual | 90 | 65 | % de satisfeitos | `avaliacoes`: % das linhas com `satisfeito` = 1 |

Dados base em `dados/`:

- `colaboradores.csv`: 664 linhas. Uma linha por pessoa por mês: área, gestor, se teve conversa 1:1, se respondeu favorável na pesquisa de clima, dias de falta, se cumpriu a meta, horas de treinamento e se pediu demissão. No relatório, as linhas aparecem sem o nome da pessoa e sem as respostas dela.
- `entregas.csv`: 3.840 linhas. Uma linha por entrega da área, com 1 se precisou de retrabalho.
- `avaliacoes.csv`: 2.880 linhas. Uma linha por avaliação do cliente interno da área.

## Painel macro

![Painel macro](painel.png)

## Maio: um gestor para de fazer 1:1

O Gestor 05, do Comercial, assume uma meta extra e cancela as conversas 1:1 com as 7 pessoas da equipe dele. Nada mais muda no mês. É 1 gestor entre 8.

**Saúde e performance das equipes** foi de 88,6% em abril para 88,1% em maio (variação de -0,4 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Saúde e performance das equipes: DPP 88,6% para 88,1%
2. Pessoas: DPP 101,4% para 99,6%
3. Engajamento: DPP 101,2% para 92,0%
4. Conversas 1:1 em dia: DPP 100,0% para 87,5%
5. Conversas 1:1 em dia / Comercial: DPP 100,0% para 50,0%
6. Conversas 1:1 em dia / Comercial / Gestor 05: DPP 100,0% para 0,0%

![Rastreamento de maio](rastreamento_mai.png)

Os dados base por trás do último indicador do caminho, em maio:

| mes | area | gestor | teve_1a1 |
|---|---|---|---|
| 5 | Comercial | Gestor 05 | 0 |
| 5 | Comercial | Gestor 05 | 0 |
| 5 | Comercial | Gestor 05 | 0 |

Os indicadores da ponta que mais tiraram de Saúde e performance das equipes em maio (`impacto_no_topo`, em pontos de DPP):

- Conversas 1:1 em dia / Comercial / Gestor 05: -1,56
- Clima favorável / Financeiro / Gestor 04: -0,74
- Absenteísmo / Comercial / Gestor 06: -0,47
- Retrabalho / Financeiro: -0,33
- Avaliação do cliente interno / Tecnologia: -0,21

![Impacto no topo em maio](impacto_mai.png)

## Agosto: os pedidos de demissão

Depois de 2 meses de clima em queda e faltas em alta, 2 pessoas da equipe pedem demissão e as metas da equipe caem.

**Saúde e performance das equipes** foi de 82,8% em julho para 79,5% em agosto (variação de -3,2 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Saúde e performance das equipes: DPP 82,8% para 79,5%
2. Pessoas: DPP 90,0% para 86,4%
3. Permanência: DPP 94,0% para 83,8%
4. Pedidos de demissão: DPP 100,0% para 83,3%
5. Pedidos de demissão / Comercial: DPP 100,0% para 33,3%

![Rastreamento de agosto](rastreamento_ago.png)

Os dados base por trás do último indicador do caminho, em agosto:

| mes | area | gestor | pediu_demissao |
|---|---|---|---|
| 8 | Comercial | Gestor 05 | 1 |
| 8 | Comercial | Gestor 05 | 1 |

Os indicadores da ponta que mais tiraram de Saúde e performance das equipes em agosto (`impacto_no_topo`, em pontos de DPP):

- Metas cumpridas / Comercial / Gestor 05: -2,23
- Pedidos de demissão / Comercial: -2,08
- Absenteísmo / Tecnologia / Gestor 07: -1,18
- Absenteísmo / Operações / Gestor 02: -0,24
- Absenteísmo / Financeiro / Gestor 03: -0,24

![Impacto no topo em agosto](impacto_ago.png)

## Como ler

Em maio, o único sinal é um sim/não: as conversas 1:1 de uma equipe não aconteceram. O clima de junho, as faltas de julho e os pedidos de demissão de agosto vêm depois, nessa ordem. Quem age em maio tem 3 meses de vantagem.

No painel macro, o grupo Pessoas cai em junho e só volta em setembro, quando o gestor retoma as conversas.

Indicadores de pessoas pedem cuidado: a malha para no gestor e nunca chega a quem respondeu a pesquisa de clima. Com equipes pequenas, um percentual pode identificar alguém; agrupe ou não abra.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/areas/rh-performance --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/areas/rh-performance           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

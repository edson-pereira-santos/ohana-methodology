# Imobiliária

[Todos os exemplos](../../README.md) · [English version](README.en.md)

Uma imobiliária de locação com 3 unidades, 9 corretores e 300 imóveis administrados. A malha junta o lado comercial (anúncios, visitas, propostas) e o lado da administração (vacância, inadimplência, manutenção, satisfação do proprietário), e se abre por unidade e, no comercial, por corretor.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles e as 51 aberturas abaixo (por unidade e corretor), são 66 indicadores em 6 níveis (1 + 2 + 4 + 8 + 24 + 27). Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada unidade ou corretor.

```
Desempenho da imobiliária
├── Comercial
│   ├── Captação
│   │   ├── Anúncio completo (sim/não; por unidade e corretor)
│   │   └── Tempo até publicar (por unidade e corretor)
│   └── Negócios
│       ├── Visitas que viram proposta (por unidade e corretor)
│       └── Vacância (por unidade)
└── Administração
    ├── Carteira
    │   ├── Inadimplência (por unidade)
    │   └── Manutenção no prazo (por unidade)
    └── Relacionamento
        ├── Satisfação do proprietário (por unidade)
        └── Tempo de manutenção (por unidade)
```

| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |
|---|---|---|---|---|---|
| Anúncio completo | sim/não | sim | não | todos os anúncios do mês com ficha completa? | `anuncios`: 1 (sim) se todas as linhas têm `ficha_completa` = 1, senão 0 (não) |
| Tempo até publicar | numérico | 2 | 7 | dias da captação ao anúncio | `anuncios`: média de `dias_para_publicar` |
| Visitas que viram proposta | percentual | 20 | 5 | % das visitas | `visitas`: % das linhas com `virou_proposta` = 1 |
| Vacância | percentual | 3 | 15 | % da carteira vaga | `carteira`: % das linhas com `vago` = 1 |
| Inadimplência | percentual | 2 | 10 | % da carteira com atraso > 30 dias | `carteira`: % das linhas com `aluguel_atrasado` = 1 |
| Manutenção no prazo | percentual | 95 | 70 | % das ordens | `manutencoes`: % das linhas com `no_prazo` = 1 |
| Satisfação do proprietário | percentual | 90 | 65 | % de satisfeitos | `pesquisas`: % das linhas com `satisfeito` = 1 |
| Tempo de manutenção | numérico | 3 | 10 | dias para resolver | `manutencoes`: média de `dias_para_resolver` |

Dados base em `dados/`:

- `anuncios.csv`: 648 linhas. Uma linha por imóvel captado e anunciado: unidade, corretor, se a ficha saiu completa (fotos, planta, descrição) e quantos dias levou para publicar.
- `visitas.csv`: 3.240 linhas. Uma linha por visita: unidade, corretor e se virou proposta.
- `carteira.csv`: 3.600 linhas. Uma linha por imóvel administrado por mês: se ficou vago e se o aluguel atrasou mais de 30 dias.
- `manutencoes.csv`: 900 linhas. Uma linha por ordem de manutenção: se foi resolvida no prazo e em quantos dias.
- `pesquisas.csv`: 1.080 linhas. Uma linha por resposta da pesquisa mensal com proprietários.

## Painel macro

![Painel macro](painel.png)

## Março: anúncios sem foto

O Corretor 05, da Zona Norte, publica 4 dos 6 imóveis novos do mês sem fotos e com a ficha incompleta. As visitas a esses imóveis já viram menos propostas. É 1 corretor entre 9.

**Desempenho da imobiliária** foi de 81,0% em fevereiro para 78,3% em março (variação de -2,7 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Desempenho da imobiliária: DPP 81,0% para 78,3%
2. Comercial: DPP 85,2% para 79,5%
3. Captação: DPP 89,7% para 83,1%
4. Anúncio completo: DPP 100,0% para 88,9%
5. Anúncio completo / Zona Norte: DPP 100,0% para 66,7%
6. Anúncio completo / Zona Norte / Corretor 05: DPP 100,0% para 0,0%

![Rastreamento de março](rastreamento_mar.png)

Os dados base por trás do último indicador do caminho, em março:

| mes | imovel | unidade | corretor | ficha_completa | dias_para_publicar |
|---|---|---|---|---|---|
| 3 | IM-Z5-031 | Zona Norte | Corretor 05 | 0 | 4.1 |
| 3 | IM-Z5-032 | Zona Norte | Corretor 05 | 0 | 4.1 |
| 3 | IM-Z5-033 | Zona Norte | Corretor 05 | 0 | 5.3 |

Os indicadores da ponta que mais tiraram de Desempenho da imobiliária em março (`impacto_no_topo`, em pontos de DPP):

- Anúncio completo / Zona Norte / Corretor 05: -1,39
- Inadimplência / Zona Norte: -1,04
- Visitas que viram proposta / Zona Norte / Corretor 05: -0,93
- Manutenção no prazo / Centro: -0,67
- Visitas que viram proposta / Zona Sul / Corretor 09: -0,31

![Impacto no topo em março](impacto_mar.png)

## Abril: a vacância da Zona Norte

Os anúncios fracos trazem visitas que não viram proposta, e os imóveis da Zona Norte ficam vagos por mais tempo. Os proprietários da unidade reclamam.

**Desempenho da imobiliária** foi de 78,3% em março para 74,3% em abril (variação de -4,0 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Desempenho da imobiliária: DPP 78,3% para 74,3%
2. Comercial: DPP 79,5% para 74,7%
3. Negócios: DPP 75,8% para 59,4%
4. Vacância: DPP 86,1% para 58,3%
5. Vacância / Zona Norte: DPP 83,3% para 16,7%

![Rastreamento de abril](rastreamento_abr.png)

Os dados base por trás do último indicador do caminho, em abril:

| mes | imovel | unidade | vago | aluguel_atrasado |
|---|---|---|---|---|
| 4 | ADM-Z025 | Zona Norte | 1 | 0 |
| 4 | ADM-Z028 | Zona Norte | 1 | 0 |
| 4 | ADM-Z041 | Zona Norte | 1 | 0 |

Os indicadores da ponta que mais tiraram de Desempenho da imobiliária em abril (`impacto_no_topo`, em pontos de DPP):

- Vacância / Zona Norte: -2,78
- Satisfação do proprietário / Zona Norte: -2,78
- Inadimplência / Zona Sul: -1,04
- Visitas que viram proposta / Zona Norte / Corretor 06: -0,62
- Inadimplência / Centro: -0,52

![Impacto no topo em abril](impacto_abr.png)

## Como ler

Em março o problema é um sim/não de um corretor, 1 em 9, e a queda no topo cabe na variação normal do ano. A malha leva até ele, e a tabela de anúncios mostra quais imóveis saíram sem ficha completa: a correção custa uma tarde de fotos.

Em abril o efeito aparece onde a gestão costuma olhar, vacância e satisfação do proprietário, e já é da unidade inteira. O caminho de março diz por onde começar.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/areas/imobiliaria --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/areas/imobiliaria           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

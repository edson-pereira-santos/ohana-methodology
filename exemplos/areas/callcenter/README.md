# Callcenter

[Todos os exemplos](../../README.md) · [English version](README.en.md)

Um callcenter com 15 atendentes em 3 turnos, cerca de 650 ligações por mês. A malha junta os indicadores clássicos da área (nível de serviço, abandono, tempo médio de atendimento, resolução no primeiro contato, satisfação) e se abre por turno e, onde o dado é de cada pessoa, por atendente.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles e as 84 aberturas abaixo (por turno e atendente), são 99 indicadores em 6 níveis (1 + 2 + 4 + 8 + 24 + 60). Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada turno ou atendente.

```
Qualidade do atendimento
├── Operação
│   ├── Acesso
│   │   ├── Nível de serviço (por turno)
│   │   └── Taxa de abandono (por turno)
│   └── Eficiência
│       ├── Tempo médio de atendimento (por turno e atendente)
│       └── Aderência à escala (por turno)
└── Cliente
    ├── Resolução
    │   ├── Resolução no primeiro contato (por turno e atendente)
    │   └── Rechamada em 7 dias (por turno)
    └── Experiência
        ├── Satisfação do cliente (por turno e atendente)
        └── Monitoria aprovada (sim/não; por turno e atendente)
```

| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |
|---|---|---|---|---|---|
| Nível de serviço | percentual | 80 | 50 | % atendidas em 20 s | `ligacoes`: % das linhas com `atendida_20s` = 1 |
| Taxa de abandono | percentual | 3 | 12 | % das ligações | `ligacoes`: % das linhas com `abandonada` = 1 |
| Tempo médio de atendimento | numérico | 5 | 10 | minutos | `ligacoes`: média de `duracao_min`, só linhas com `abandonada` = 0 |
| Aderência à escala | percentual | 95 | 80 | % do tempo escalado | `escala`: média de `aderencia_pct` |
| Resolução no primeiro contato | percentual | 85 | 60 | % das atendidas | `ligacoes`: % das linhas com `resolvida` = 1, só linhas com `abandonada` = 0 |
| Rechamada em 7 dias | percentual | 5 | 20 | % das atendidas | `ligacoes`: % das linhas com `rechamou_7d` = 1, só linhas com `abandonada` = 0 |
| Satisfação do cliente | percentual | 90 | 70 | % de notas 4 ou 5 | `ligacoes`: % das linhas com `satisfeito` = 1, só linhas com `abandonada` = 0 |
| Monitoria aprovada | sim/não | sim | não | monitoria do mês aprovada? | `monitorias`: 1 (sim) se todas as linhas têm `aprovada` = 1, senão 0 (não) |

Dados base em `dados/`:

- `ligacoes.csv`: 7.516 linhas. Uma linha por ligação: turno, atendente, assunto, se foi abandonada na fila, se foi atendida em 20 segundos, duração, se resolveu, se o cliente ligou de novo em 7 dias e se ficou satisfeito.
- `escala.csv`: 180 linhas. Uma linha por atendente por mês, com a aderência à escala.
- `monitorias.csv`: 180 linhas. Uma linha por atendente por mês: a monitoria de qualidade foi aprovada?

## Painel macro

![Painel macro](painel.png)

## Maio: um atendente sem treinamento

A empresa lança uma oferta nova. O Atendente 12, do turno da noite, entrou em abril e não fez o treinamento. As ligações dele sobre a oferta demoram mais, não se resolvem e o cliente liga de novo. É 1 atendente entre 15.

**Qualidade do atendimento** foi de 85,5% em abril para 82,7% em maio (variação de -2,8 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Qualidade do atendimento: DPP 85,5% para 82,7%
2. Cliente: DPP 83,7% para 78,1%
3. Experiência: DPP 96,7% para 89,6%
4. Satisfação do cliente: DPP 93,3% para 85,8%
5. Satisfação do cliente / Noite: DPP 90,0% para 67,5%
6. Satisfação do cliente / Noite / Atendente 12: DPP 87,5% para -12,5%

![Rastreamento de maio](rastreamento_mai.png)

Os dados base por trás do último indicador do caminho, em maio:

| mes | ligacao | turno | atendente | assunto | abandonada | atendida_20s | duracao_min | resolvida | rechamou_7d | satisfeito |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | L-05-0462 | Noite | Atendente 12 | Oferta nova | 0 | 0 | 12.7 | 0 | 1 | 0 |
| 5 | L-05-0463 | Noite | Atendente 12 | Oferta nova | 0 | 1 | 14.1 | 1 | 0 | 0 |
| 5 | L-05-0466 | Noite | Atendente 12 | Oferta nova | 0 | 1 | 14.9 | 0 | 0 | 0 |

Os indicadores da ponta que mais tiraram de Qualidade do atendimento em maio (`impacto_no_topo`, em pontos de DPP):

- Rechamada em 7 dias / Noite: -1,25
- Satisfação do cliente / Noite / Atendente 12: -0,83
- Monitoria aprovada / Noite / Atendente 12: -0,83
- Resolução no primeiro contato / Noite / Atendente 12: -0,67
- Aderência à escala / Manhã: -0,61

![Impacto no topo em maio](impacto_mai.png)

## Junho: a fila da noite

As rechamadas voltam para a fila do turno da noite, que não dá conta: sobe o abandono, cai o nível de serviço e cai a satisfação.

**Qualidade do atendimento** foi de 82,7% em maio para 72,3% em junho (variação de -10,4 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Qualidade do atendimento: DPP 82,7% para 72,3%
2. Operação: DPP 87,3% para 73,9%
3. Acesso: DPP 93,1% para 60,5%
4. Taxa de abandono: DPP 101,0% para 65,8%
5. Taxa de abandono / Noite: DPP 101,0% para -4,5%

![Rastreamento de junho](rastreamento_jun.png)

Os dados base por trás do último indicador do caminho, em junho:

| mes | ligacao | turno | atendente | assunto | abandonada | atendida_20s | duracao_min | resolvida | rechamou_7d | satisfeito |
|---|---|---|---|---|---|---|---|---|---|---|
| 6 | L-06-0413 | Noite | - | Fatura | 1 | 0 | - | - | - | - |
| 6 | L-06-0414 | Noite | - | Fatura | 1 | 0 | - | - | - | - |
| 6 | L-06-0415 | Noite | - | Suporte | 1 | 0 | - | - | - | - |

Os indicadores da ponta que mais tiraram de Qualidade do atendimento em junho (`impacto_no_topo`, em pontos de DPP):

- Taxa de abandono / Noite: -4,40
- Nível de serviço / Noite: -3,83
- Rechamada em 7 dias / Tarde: -1,25
- Satisfação do cliente / Noite / Atendente 13: -1,15
- Satisfação do cliente / Noite / Atendente 14: -1,13

![Impacto no topo em junho](impacto_jun.png)

## Como ler

Em maio, a supervisão olharia o turno da noite inteiro, ou faria monitoria de todos. A malha aponta 1 atendente, e as ligações dele no mês mostram o assunto: a oferta nova. A ação é um treinamento, não uma campanha para o turno.

Em junho, o problema já não é de uma pessoa: o turno da noite inteiro sofre com as rechamadas de maio. O `impacto_no_topo` mostra isso: os 2 indicadores que mais pesam, abandono e nível de serviço, são do turno da noite, e a satisfação cai com vários atendentes do turno.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/areas/callcenter --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/areas/callcenter           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

# Gestão de projetos remotos

[Todos os exemplos](../../README.md) · [English version](README.en.md)

Uma carteira de 4 projetos tocados por 12 pessoas que trabalham remotamente, em fusos diferentes. A malha junta a entrega (marcos no prazo, atraso, aceite, bugs) e a colaboração à distância (atualização assíncrona diária, tempo de resposta a bloqueios, bem-estar, horas de reunião), e se abre por projeto e, onde o dado é de cada pessoa, por pessoa.

Todos os dados são fictícios, gerados por `gerar_dados.py` com semente fixa. Os valores ótimo e péssimo também são fictícios: cada equipe define os seus.

## A malha

A malha acompanha 8 indicadores. Somando os 7 grupos acima deles e as 58 aberturas abaixo (por projeto e pessoa), são 73 indicadores em 6 níveis (1 + 2 + 4 + 8 + 32 + 26). Cada abertura é o mesmo indicador, calculado só sobre as linhas de cada projeto ou pessoa.

```
Saúde da carteira remota
├── Entrega
│   ├── Prazo
│   │   ├── Marcos no prazo (por projeto)
│   │   └── Atraso dos marcos (por projeto)
│   └── Qualidade
│       ├── Aceite na primeira revisão (por projeto)
│       └── Bugs na homologação (por projeto)
└── Colaboração
    ├── Comunicação
    │   ├── Atualização assíncrona (sim/não; por projeto e pessoa)
    │   └── Resposta a bloqueio (por projeto e pessoa)
    └── Pessoas
        ├── Bem-estar (por projeto)
        └── Horas de reunião (por projeto)
```

| Indicador | Tipo | Ótimo | Péssimo | Unidade | Cálculo sobre os dados base |
|---|---|---|---|---|---|
| Marcos no prazo | percentual | 95 | 60 | % dos marcos | `marcos`: % das linhas com `no_prazo` = 1 |
| Atraso dos marcos | numérico | 0 | 5 | dias por marco | `marcos`: média de `atraso_dias` |
| Aceite na primeira revisão | percentual | 90 | 60 | % das entregas | `entregas`: % das linhas com `aceita_na_1a_revisao` = 1 |
| Bugs na homologação | numérico | 0,5 | 4 | bugs por entrega | `entregas`: média de `bugs_na_homologacao` |
| Atualização assíncrona | sim/não | sim | não | atualizou todos os dias? | `atualizacoes`: 1 (sim) se todas as linhas têm `atualizou_todo_dia` = 1, senão 0 (não) |
| Resposta a bloqueio | numérico | 2 | 24 | horas até responder | `bloqueios`: média de `horas_para_resposta` |
| Bem-estar | percentual | 90 | 60 | % de respostas positivas | `pulso`: % das linhas com `bem_estar` = 1 |
| Horas de reunião | numérico | 4 | 12 | horas por pessoa por semana | `pulso`: média de `horas_reuniao_semana` |

Dados base em `dados/`:

- `bloqueios.csv`: 624 linhas. Uma linha por bloqueio registrado: projeto, quem precisava resolver e em quantas horas respondeu.
- `atualizacoes.csv`: 156 linhas. Uma linha por pessoa por projeto por mês: escreveu a atualização assíncrona em todos os dias de trabalho?
- `marcos.csv`: 480 linhas. Uma linha por marco do cronograma: se saiu no prazo e quantos dias atrasou.
- `entregas.csv`: 576 linhas. Uma linha por entrega: se foi aceita na primeira revisão e quantos bugs apareceram na homologação.
- `pulso.csv`: 156 linhas. Uma linha por pessoa por projeto por mês: pesquisa rápida de bem-estar e horas de reunião por semana.

## Painel macro

![Painel macro](painel.png)

## Março: uma pessoa em outro fuso

A Pessoa 07, a única do Projeto Beta que conhece a integração de pagamentos, passa a trabalhar num fuso 5 horas à frente. Ela para de escrever a atualização assíncrona do dia, e os bloqueios que só ela resolve passam a esperar mais de um dia. Os marcos do mês ainda saem.

**Saúde da carteira remota** foi de 97,4% em fevereiro para 95,6% em março (variação de -1,8 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Saúde da carteira remota: DPP 97,4% para 95,6%
2. Colaboração: DPP 100,1% para 96,0%
3. Comunicação: DPP 97,4% para 90,0%
4. Resposta a bloqueio: DPP 94,9% para 86,3%
5. Resposta a bloqueio / Projeto Beta: DPP 95,0% para 60,5%
6. Resposta a bloqueio / Projeto Beta / Pessoa 07: DPP 95,8% para -41,6%

![Rastreamento de março](rastreamento_mar.png)

Os dados base por trás do último indicador do caminho, em março:

| mes | bloqueio | projeto | resolvido_por | horas_para_resposta |
|---|---|---|---|---|
| 3 | B-Bet-03-073 | Projeto Beta | Pessoa 07 | 36.4 |
| 3 | B-Bet-03-074 | Projeto Beta | Pessoa 07 | 35.3 |
| 3 | B-Bet-03-072 | Projeto Beta | Pessoa 07 | 31.7 |

Os indicadores da ponta que mais tiraram de Saúde da carteira remota em março (`impacto_no_topo`, em pontos de DPP):

- Resposta a bloqueio / Projeto Beta / Pessoa 07: -1,07
- Atualização assíncrona / Projeto Beta / Pessoa 07: -0,78
- Bugs na homologação / Projeto Gama: -0,22
- Horas de reunião / Projeto Alfa: -0,13
- Horas de reunião / Projeto Gama: -0,08

![Impacto no topo em março](impacto_mar.png)

## Abril: o projeto escorrega

O Projeto Beta perde marcos, as entregas voltam da revisão com bugs e a equipe faz o dobro de reuniões para compensar.

**Saúde da carteira remota** foi de 95,6% em março para 79,8% em abril (variação de -15,8 pontos).

O `rastrear` desce pelo filho que mais puxou para baixo em cada nível:

1. Saúde da carteira remota: DPP 95,6% para 79,8%
2. Entrega: DPP 95,2% para 68,3%
3. Prazo: DPP 90,4% para 60,5%
4. Marcos no prazo: DPP 85,7% para 50,0%
5. Marcos no prazo / Projeto Beta: DPP 85,7% para -57,1%

![Rastreamento de abril](rastreamento_abr.png)

Os dados base por trás do último indicador do caminho, em abril:

| mes | marco | projeto | no_prazo | atraso_dias |
|---|---|---|---|---|
| 4 | M-Bet-04-01 | Projeto Beta | 0 | 9 |
| 4 | M-Bet-04-02 | Projeto Beta | 0 | 9 |
| 4 | M-Bet-04-04 | Projeto Beta | 0 | 7 |

Os indicadores da ponta que mais tiraram de Saúde da carteira remota em abril (`impacto_no_topo`, em pontos de DPP):

- Marcos no prazo / Projeto Beta: -4,46
- Aceite na primeira revisão / Projeto Beta: -3,47
- Atraso dos marcos / Projeto Beta: -2,88
- Bem-estar / Projeto Beta: -2,60
- Horas de reunião / Projeto Beta: -1,80

![Impacto no topo em abril](impacto_abr.png)

## Como ler

Em equipes remotas, ninguém vê a mesa vazia. A malha vê: em março, a atualização que não foi escrita e as horas de espera nos bloqueios apontam a mesma pessoa, antes de qualquer marco atrasar.

A saída de abril não é cobrar a pessoa, é desenhar o trabalho: horário de sobreposição combinado e uma segunda pessoa que conheça a integração. Os dados de maio em diante mostram o efeito.

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py exemplos/areas/projetos-remotos --gerar   # gera os dados, monta a malha, escreve este README
python ohana_malha.py exemplos/areas/projetos-remotos           # só monta e escreve, com os CSVs que estiverem em dados/
```

Para usar com os seus dados: copie esta pasta, troque os CSVs de `dados/` e ajuste o `malha.json`.

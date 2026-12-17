# Exemplos de uso

[English version](README.en.md)

Todos os exemplos usam a mesma rotina (`ohana_malha.py`) e os mesmos cálculos (`ohana.py`). O que muda de um para outro são os dados base, a árvore de indicadores no `malha.json` e o resultado. Todos os dados são fictícios.

Em cada exemplo, um problema pequeno na operação (uma pessoa, uma tarefa, um sim/não) é escondido nos dados. O README de cada pasta mostra o painel macro, o caminho do `rastrear` do topo até o problema e os indicadores da ponta que mais pesaram no mês seguinte.

Cada exemplo acompanha 8 indicadores medidos. Acima deles ficam os grupos e o indicador geral; abaixo, as aberturas por unidade e por pessoa. A coluna "Na malha" conta tudo isso.

## Exemplos macro

| Exemplo | Medidos | Na malha | Níveis | O problema pequeno | Onde o `rastrear` chega |
|---|---|---|---|---|---|
| [Malha pequena: uma equipe, um produto, 4 níveis](01-malha-pequena/README.md) | 8 | 15 | 4 | junho: uma resposta sim/não vira não (topo: -12,0 pontos) | Revisão de código |
| [Malha completa: equipe de software com 4 projetos](02-malha-completa/README.md) | 8 | 71 | 6 | setembro: uma tarefa travada (topo: -1,4 pontos) | Lead time / Projeto C / Pessoa 08 |

## Exemplos por área

| Exemplo | Medidos | Na malha | Níveis | O problema pequeno | Onde o `rastrear` chega |
|---|---|---|---|---|---|
| [Callcenter](areas/callcenter/README.md) | 8 | 99 | 6 | maio: um atendente sem treinamento (topo: -2,8 pontos) | Satisfação do cliente / Noite / Atendente 12 |
| [CRM comercial](areas/crm-comercial/README.md) | 8 | 75 | 6 | abril: leads esperando (topo: -2,2 pontos) | Tempo até o primeiro contato / Região Sul / Vendedor 07 |
| [Financeiro](areas/financeiro/README.md) | 8 | 57 | 6 | julho: uma conciliação parada (topo: 0,0 pontos) | Conciliação bancária em dia / Filial Sul / Analista 04 |
| [Imobiliária](areas/imobiliaria/README.md) | 8 | 66 | 6 | março: anúncios sem foto (topo: -2,7 pontos) | Anúncio completo / Zona Norte / Corretor 05 |
| [Gestão de projetos remotos](areas/projetos-remotos/README.md) | 8 | 73 | 6 | março: uma pessoa em outro fuso (topo: -1,8 pontos) | Resposta a bloqueio / Projeto Beta / Pessoa 07 |
| [Gestão de equipes: performance (RH)](areas/rh-performance/README.md) | 8 | 79 | 6 | maio: um gestor para de fazer 1:1 (topo: -0,4 pontos) | Conversas 1:1 em dia / Comercial / Gestor 05 |

## Como rodar

Da raiz do repositório:

```bash
python ohana_malha.py --todos --gerar   # gera os dados e escreve os README e gráficos de todos
python ohana_malha.py exemplos/areas/financeiro   # um só, com os CSVs que estiverem em dados/
```

## Para montar a sua malha

1. Copie a pasta do exemplo mais parecido com a sua área.
2. Troque os CSVs de `dados/` pelos seus. Cada tabela precisa de uma coluna `mes` (1 a 12) e uma linha por evento: tarefa, ligação, venda, pagamento.
3. No `malha.json`, ajuste a árvore, o valor ótimo e o valor péssimo de cada indicador, o cálculo (`media`, `percentual`, `todos`, `contagem`, `soma`, `razao`) e as colunas de `abrir_por`.
4. Rode `python ohana_malha.py <sua pasta>`. O `malha.en.json` é opcional: só serve para o relatório em inglês.

O valor ótimo e o valor péssimo de cada indicador são definidos pela equipe, como pede o guia. Os dos exemplos são fictícios.

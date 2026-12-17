# Usage examples

[Versão em português](README.md)

Every example uses the same routine (`ohana_malha.py`) and the same calculations (`ohana.py`). What changes between them is the base data, the indicator tree in `malha.json` and the result. All data is fictional.

In each example, a small operational problem (one person, one task, one yes/no) is hidden in the data. Each folder's README shows the macro dashboard, the `rastrear` path from the top down to the problem and the leaf indicators that weighed most in the following month.

Each example tracks 8 measured indicators. Above them sit the groups and the overall indicator; below them, the breakdowns by unit and by person. The "In the tree" column counts all of these.

## General examples

| Example | Measured | In the tree | Levels | The small problem | Where `rastrear` ends |
|---|---|---|---|---|---|
| [Small tree: one team, one product, 4 levels](01-malha-pequena/README.en.md) | 8 | 15 | 4 | June: a yes/no answer turns into no (top: -12.0 points) | Code review |
| [Full tree: a software team with 4 projects](02-malha-completa/README.en.md) | 8 | 71 | 6 | September: a blocked task (top: -1.4 points) | Lead time / Project C / Person 08 |

## Examples by area

| Example | Measured | In the tree | Levels | The small problem | Where `rastrear` ends |
|---|---|---|---|---|---|
| [Call center](areas/callcenter/README.en.md) | 8 | 99 | 6 | May: an agent without training (top: -2.8 points) | Customer satisfaction / Night / Agent 12 |
| [Sales CRM](areas/crm-comercial/README.en.md) | 8 | 75 | 6 | April: leads waiting (top: -2.2 points) | Time to first contact / South Region / Salesperson 07 |
| [Finance](areas/financeiro/README.en.md) | 8 | 57 | 6 | July: a stalled reconciliation (top: 0.0 points) | Bank reconciliation up to date / South Branch / Analyst 04 |
| [Real estate agency](areas/imobiliaria/README.en.md) | 8 | 66 | 6 | March: listings without photos (top: -2.7 points) | Complete listing / North Side / Agent 05 |
| [Remote project management](areas/projetos-remotos/README.en.md) | 8 | 73 | 6 | March: one person in another time zone (top: -1.8 points) | Blocker response / Project Beta / Person 07 |
| [Team management: performance (HR)](areas/rh-performance/README.en.md) | 8 | 79 | 6 | May: a manager stops holding 1:1s (top: -0.4 points) | 1:1 meetings up to date / Sales / Manager 05 |

## How to run

From the repository root:

```bash
python ohana_malha.py --todos --gerar   # generates the data and writes every README and chart
python ohana_malha.py exemplos/areas/financeiro   # a single one, using the CSV files in dados/
```

## Building your own tree

1. Copy the folder of the example closest to your area.
2. Replace the CSV files in `dados/` with yours. Each table needs a `mes` (month, 1 to 12) column and one row per event: task, call, sale, payment.
3. In `malha.json`, adjust the tree, each indicator's optimal and worst values, the calculation (`media`, `percentual`, `todos`, `contagem`, `soma`, `razao`: mean, percentage, all, count, sum, ratio) and the `abrir_por` (break down by) columns.
4. Run `python ohana_malha.py <your folder>`. `malha.en.json` holds the English texts and is optional.

Each indicator's optimal and worst values are set by the team, as the guide asks. The ones in the examples are fictional.

# ohana-methodology

[Versão em português](README.md)

The **Ohana Methodology** calculations in Python: trend, update rate, probability and distance for team indicators, plus the macro indicator and the cascade from base data to the top of the pyramid.

Ohana is a method for team leaders to know, from data, whether the team is improving, getting worse or stable, and where it is heading. The official implementation guide (free, in Portuguese) is at [ohanamethodology.org](https://www.ohanamethodology.org).

![Dashboard of a fictional team: status of each indicator](ohana_painel.png)

The code, notebook and chart are in Portuguese, the language of the original paper. Function names map to the paper as follows.

## What the code implements

Everything comes from the *Ohana Methodology Guide* (sections 4 to 6) and the paper (sections 4.2 to 4.4). Anything in neither is marked as an extension. The tests reproduce the guide's worked example.

| Methodology | Function | Formula |
|---|---|---|
| Indicator types: situational, numerical, percentage | `Indicador` | situational stores yes/no as 1/0 |
| Optimal Value (VO) and Worst Value (VP) | `Indicador(vo=..., vp=...)` | lower-is-better works with VO < VP |
| Crossing Technique (macro indicator) | `macro` | value, VO and VP = mean of the children |
| Pyramid: base data, specific, macro | `indicador_de_dados`, `macro` | mean of the base data, period by period |
| Missing value is recorded as missing, never estimated | `None` in the series | ignored in every calculation |
| Trend (Eq. 1) | `tendencia` | mean over the period |
| Update rate (Eq. 2) | `taxa_atualizacao` | weight of the comparison period; effect in points and in % |
| Probability (Eq. 3) | `probabilidade`, `probabilidade_melhora`, `probabilidade_historica` | m / n, over transitions or over events |
| Complement, union, intersection (Eq. 4 to 6) | `complementar`, `uniao`, `intersecao`, `condicional_historica` | 1 - P(A); P(A)+P(B)-P(A∩B); P(A)·P(B\|A) |
| Distance (Eq. 7 to 12) | `distanciamento` | DOP, DVP, DVO, DPP, DPO, DPPO |
| Extension: normalized macro | `macro_normalizado` | mean of the children's DPP |
| Extension: tracing | `contribuicoes`, `rastrear`, `impacto_no_topo` | how much each child moved the parent's DPP; the path from the top to the source of a drop |
| Extension: tree from data | `ohana_malha.py` | reads the tree from a `malha.json` and the base data from CSV files; builds the tree, traces it and writes the report |

Distance measures: **DPP** is the share of the way from worst to optimal already covered (0% = at worst, 100% = at optimal); **DPO** is what is left (DPP + DPO = 100%); **DPPO** = DPP / DPO (above 1 means closer to optimal, 1 is the midpoint).

## Example output

A fictional IT support team, 12 months:

- first-response SLA covered 83% of the way from worst to optimal; resolution SLA covered 68%, the furthest behind;
- in the 6 months after a knowledge base was adopted in July, reopened tickets ran 20% below the yearly trend and production failures 28.6% below;
- the team reported being motivated in 8 of 12 months (67%).

## How to run

Python 3.10 or newer. The module uses only the standard library; the chart uses matplotlib.

```bash
git clone https://github.com/edson-pereira-santos/ohana-methodology
cd ohana-methodology
pip install -r requirements.txt
python ohana.py                # prints the dashboard and saves ohana_painel.png
python ohana_malha.py --todos  # builds the 8 trees in exemplos/ and writes each one's README and charts
python -m pytest               # 26 tests (or: python test_ohana.py)
```

Notebooks (in Portuguese): `Ohana_Indicadores.ipynb` covers the 4 control techniques; `Ohana_Malha_Completa.ipynb` walks through the full tree (8 measured indicators, broken down into 71 points in the tree), from the overall indicator down to tasks.

## Implementation choices

1. **Update rate.** Eq. 2 reads "comparison period / analysis period". As in the guide, the analysis period is the whole series and the rate is the weight of the comparison period (2 of 6 weeks = 33%). The effect is given in points (comparison mean minus trend, as in the guide) and in % (ratio of means). Confirmed by the author.
2. **Probability.** The guide counts transitions between consecutive measurements (up or down); the paper talks about events. The code offers both counts.
3. **DPPO.** The guide says a DPPO near 1 means the midpoint, which matches the equations. The paper says 50%; the next version fixes it.
4. **Macro with children of different scale or direction.** A plain mean can show improvement where one child got worse (the notebook has an example). The `macro_normalizado` extension averages each child's DPP instead. The paper's rule stays the default in `macro`.

## Usage examples

[`exemplos/`](exemplos/README.md) holds 8 trees built by the same routine, `ohana_malha.py`. What changes between them is the base data and the indicator tree, described in a `malha.json` file. In each one, a small operational problem is hidden in the data, and the indicators lead back to it. Every example has a README in English and in Portuguese.

Two general examples:

- **Small tree**: 8 measured indicators plus the groups above them, 15 indicators in 4 levels, for one team and one product. A starting point, or a fit for a small company.
- **Full tree**: the same 8 indicators, broken down by project and by person, add up to 71 indicators in 6 levels, for 10 people, 4 projects and 100 tasks a month. The tree reaches down to the operation.

Six examples by area: call center, real estate agency, team management (HR), remote projects, finance and sales CRM. Each one measures 8 indicators. With the groups above and the breakdowns by unit and by person below, the tree has 57 to 99 indicators.

To use your own data, copy the closest example folder, replace the CSV files and adjust `malha.json`.

### The full tree

- **Overall quality** splits into delivery and service.
- **Delivery** covers flow and product; **service** covers stability and support.
- **8 indicators** sit under them: deployment frequency, lead time, change failure rate, code review (yes/no), availability, recovery time, SLA met and customer satisfaction. They follow DORA, ISO/IEC 25010 and ITIL.
- Each indicator opens by project. Lead time and code review go down to each person in the project.

The data tells a story:

- **September.** One task in Project C is blocked for 24 days, and 10 teammates' tasks wait on it.
  - Overall quality drops only 1.4 points, within normal variation. Flow, two levels down, drops 18.
  - `rastrear` walks from the top to the person whose tasks were late in 6 steps. The dependency field on those tasks names the blocked one.
- **October.** Project C releases the backlog at once: deployments fail, tasks skip review, a 9-hour incident hits and tickets double.
  - Overall quality drops 21 points.
  - `impacto_no_topo` shows the 5 indicators that pulled it down most are all from Project C.

![September trace](exemplos/02-malha-completa/rastreamento_set.png)

## Not covered yet

- real data (all examples are fictional);
- separating two causes in different branches in the same month: `rastrear` follows one path (use `impacto_no_topo` to see all);
- empirical validation of whether the chosen indicators measure what they claim;
- non-equiprobable events or Bayesian updating (listed in the paper as future work);
- forecasting: the paper's trend is the period mean, not a regression.

## References

- SANTOS, Edson Pereira. **Ohana Methodology Guide**. Version 1.0. 2026. DOI: [10.5281/zenodo.21331238](https://doi.org/10.5281/zenodo.21331238). Available at [ohanamethodology.org](https://www.ohanamethodology.org).
- SANTOS, Edson Pereira. **Metodologia Ohana - Criando Equipes de Alta Performance** (Ohana Methodology: Building High-Performing Teams). Revised version, 2026. Preprint. DOI: [10.29327/7887619](https://doi.org/10.29327/7887619).
- First version of the paper: 2022, DOI [10.29327/764906](https://doi.org/10.29327/764906).

## Author

Edson Pereira Santos, IT manager and master's student in Software Engineering. [edson.eti.br](https://www.edson.eti.br) · ORCID [0000-0003-2296-396X](https://orcid.org/0000-0003-2296-396X)

## License

MIT. See [LICENSE](LICENSE).

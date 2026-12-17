# ohana-methodology

[English version](README.en.md)

Cálculos da **Metodologia Ohana** em Python: tendência, taxa de atualização, probabilidade e distanciamento de indicadores de equipe, mais o indicador macro e a cascata de dados base até o topo da pirâmide.

A Ohana é um método para o líder saber, com dados, se a equipe está melhorando, piorando ou estável, e para onde tende. O guia oficial de implantação, gratuito, está em [ohanamethodology.org](https://www.ohanamethodology.org).

![Painel de uma equipe fictícia: situação de cada indicador](ohana_painel.png)

## O problema

"Como a equipe está?" costuma ter resposta de percepção. A Ohana troca essa resposta por indicadores com 2 referências definidas pela equipe, o **valor ótimo** e o **valor péssimo**, e por 4 técnicas que olham o histórico de cada indicador.

No exemplo deste repositório (equipe de suporte fictícia, 12 meses), isso vira frases como:

- o SLA de solução percorreu 68% do caminho entre o péssimo e o ótimo; é o indicador mais atrasado;
- nos 6 meses depois da base de conhecimento adotada em julho, chamados reabertos ficaram 20% abaixo da tendência do ano e falhas em produção, 28,6% abaixo;
- a equipe esteve motivada em 8 de 12 meses (67%); num mês motivado, a chance de o SLA de solução bater 85% foi de 37,5%.

## O que o código implementa

Tudo vem do *Ohana Methodology Guide* (seções 4 a 6) e do artigo (seções 4.2 a 4.4). O que não está em nenhum dos dois é marcado como extensão. Os testes reproduzem o exemplo resolvido do guia.

| Metodologia | Função | Fórmula |
|---|---|---|
| Tipos de indicador: situacional, numérico, percentual | `Indicador` | situacional guarda sim/não como 1/0 |
| Valor Ótimo e Valor Péssimo | `Indicador(vo=..., vp=...)` | menor-é-melhor funciona com VO < VP |
| Técnica de Cruzamento (indicador macro) | `macro` | valor, VO e VP = média dos filhos |
| Pirâmide: dados base, específicos, macro | `indicador_de_dados`, `macro` | média dos dados base, período a período |
| Valor não coletado fica ausente, sem estimativa | `None` na série | ignorado em todos os cálculos |
| Campos do Mapa da Cadeia de Indicadores | `Indicador(fonte=..., cadencia=..., responsavel=...)` | |
| Tendência (Eq. 1) | `tendencia` | média do período |
| Taxa de atualização (Eq. 2) | `taxa_atualizacao` | peso do período de comparação; efeito em pontos e em % |
| Probabilidade (Eq. 3) | `probabilidade`, `probabilidade_melhora`, `probabilidade_historica` | m / n, por transições ou por eventos |
| Complementar, união, interseção (Eq. 4 a 6) | `complementar`, `uniao`, `intersecao`, `condicional_historica` | 1 - P(A); P(A)+P(B)-P(A∩B); P(A)·P(B\|A) |
| Distanciamento (Eq. 7 a 12) | `distanciamento` | DOP, DVP, DVO, DPP, DPO, DPPO |
| Extensão: macro normalizado | `macro_normalizado` | média do DPP dos filhos |
| Extensão: rastreamento | `contribuicoes`, `rastrear`, `impacto_no_topo` | quanto cada filho moveu o DPP do pai; o caminho do topo até a origem de uma queda |
| Extensão: malha a partir dos dados | `ohana_malha.py` | lê a árvore de um `malha.json` e os dados base em CSV; monta a malha, rastreia e escreve o relatório |

O processo (Analisar, Mensurar, Controlar) e os 5 segmentos (Pessoas, Equipes, Atividades, Projetos, Produtos) são o método de trabalho; no código, o segmento é só um rótulo do indicador.

## Como rodar

Requer Python 3.10 ou mais novo. O módulo usa só a biblioteca padrão; o gráfico usa matplotlib.

```bash
git clone https://github.com/edson-pereira-santos/ohana-methodology
cd ohana-methodology
pip install -r requirements.txt
python ohana.py                # imprime o painel e salva ohana_painel.png
python ohana_malha.py --todos  # monta as 8 malhas de exemplos/ e escreve o README e os gráficos de cada uma
python -m pytest               # 26 testes (ou: python test_ohana.py)
```

Para o passo a passo comentado, abra no Jupyter ou no Google Colab:

- `Ohana_Indicadores.ipynb`: as 4 técnicas de controle numa equipe pequena;
- `Ohana_Malha_Completa.ipynb`: a malha completa (8 indicadores medidos, abertos em 71 pontos da malha), do indicador geral até as tarefas, passo a passo.

Para usar com os seus indicadores:

```python
import ohana as oh

sla = oh.Indicador("SLA (%)", "percentual", vo=95, vp=70, valores=[78, 81, 84, 87])
erros = oh.Indicador("Erros por semana", "numerico", vo=0, vp=20, valores=[12, 9, 10, 6])

print(sla.distanciamento())   # DOP, DVP, DVO, DPP, DPO, DPPO
print(sla.tendencia)          # 82.5
print(sla.probabilidade_melhora())   # 1.0: subiu nas 3 transições
print(oh.taxa_atualizacao(sla.serie, n_comparacao=2))
# taxa 0,5; média da comparação 85,5 contra tendência 82,5: efeito +3 pontos (+3,6%)
```

## Saída de exemplo

Números fictícios:

```
Indicador                                 VA   Tend.      VO      VP     DPP     DPO     DPPO
----------------------------------------------------------------------------------------------
SLA de 1ª resposta (%)                 95,00   90,67   98,00   80,00   83,3%   16,7%     5,00
SLA de solução (%)                     87,00   82,42   95,00   70,00   68,0%   32,0%     2,12
Chamados reabertos (%)                  4,00    7,08    2,00   15,00   84,6%   15,4%     5,50
Falhas em produção (por mês)            3,00    4,67    0,00   10,00   70,0%   30,0%     2,33
Equipe motivada (pesquisa mensal)       1,00    0,67    1,00    0,00  100,0%    0,0%      inf
Cumprimento de SLA (macro)             91,00   86,54   96,50   75,00   74,4%   25,6%     2,91
```

Como ler:

- **VA**: valor atual (último mês). **Tend.**: média do período.
- **DPP**: quanto do caminho do péssimo ao ótimo o indicador já percorreu. 0% = no péssimo, 100% = no ótimo.
- **DPO**: quanto falta até o ótimo. DPP + DPO = 100%.
- **DPPO**: DPP / DPO. Acima de 1, mais perto do ótimo; 1 é o ponto médio; infinito quando o indicador está no ótimo.

## Decisões de implementação

1. **Taxa de atualização.** A Eq. 2 diz "período de comparação / período de análise". Como no guia, o período de análise é a série inteira e a taxa é o peso do período de comparação (2 de 6 semanas = 33%). O efeito vem em pontos (média da comparação menos a tendência, como no guia) e em % (razão das médias). Definição confirmada pelo autor.
2. **Probabilidade.** O guia conta transições entre medições seguidas (subiu ou desceu); o artigo fala de eventos. O código oferece as duas contagens.
3. **DPPO.** O guia diz que DPPO perto de 1 indica o ponto médio, o que bate com as equações (no ponto médio DPP = DPO = 0,5). O artigo diz 50%; a próxima versão corrige.
4. **Macro com filhos de escala ou sentido diferentes.** A média simples pode mostrar melhora onde houve piora (o notebook tem um exemplo em que o macro sobe de 33% para 117% enquanto um filho piora). A extensão `macro_normalizado` faz a média do DPP de cada filho. A regra do guia e do artigo continua sendo a padrão em `macro`.

## Exemplos de uso

Em [`exemplos/`](exemplos/README.md) há 8 malhas montadas pela mesma rotina, `ohana_malha.py`. O que muda de uma para outra são os dados base e a árvore de indicadores, descrita num `malha.json`. Em cada uma, um problema pequeno na operação está escondido nos dados, e os indicadores levam até ele.

Dois exemplos macro:

- **Malha pequena**: 8 indicadores medidos e os grupos acima deles, 15 indicadores em 4 níveis, para uma equipe com um produto. Serve para empresa pequena ou para quem está começando.
- **Malha completa**: os mesmos 8 indicadores, abertos por projeto e por pessoa, somam 71 indicadores em 6 níveis, para 10 pessoas, 4 projetos e 100 tarefas por mês. A malha chega até a operação.

Seis exemplos por área: callcenter, imobiliária, gestão de equipes (RH), projetos remotos, financeiro e CRM comercial. Cada um mede 8 indicadores. Com os grupos acima e as aberturas por unidade e por pessoa abaixo, a malha fica com 57 a 99 indicadores.

Todos os exemplos têm README em português e em inglês.

Para usar com os seus dados, copie a pasta do exemplo mais parecido, troque os CSVs e ajuste o `malha.json`.

### A malha completa

```
Qualidade geral
├── Qualidade da entrega
│   ├── Fluxo ........... Frequência de deploy, Lead time
│   └── Produto ......... Taxa de falha de mudanças, Revisão de código (sim/não)
└── Qualidade do serviço
    ├── Estabilidade .... Disponibilidade, Tempo de recuperação
    └── Atendimento ..... SLA cumprido, Satisfação do cliente
```

Cada um dos 8 indicadores se abre por projeto. Lead time e Revisão de código descem até a pessoa no projeto. Os 8 seguem referências de mercado: as métricas DORA, a ISO/IEC 25010 e o ITIL. Os valores ótimo e péssimo são fictícios.

Os dados contam uma história:

- **Setembro.** Uma tarefa do Projeto C trava por 24 dias, e 10 tarefas de colegas esperam por ela. A Qualidade geral cai só 1,4 ponto, dentro da variação normal do ano. O Fluxo, dois níveis abaixo, cai 18. O `rastrear` desce do topo em 6 passos até a pessoa cujas tarefas atrasaram. O campo de dependência das tarefas dela aponta a tarefa travada.
- **Outubro.** O Projeto C solta o atraso de uma vez. Deploys falham, tarefas saem sem revisão, um incidente derruba o sistema por 9 horas e os chamados dobram. A Qualidade geral cai 21 pontos. O `impacto_no_topo` mostra que os 5 indicadores que mais puxaram essa queda são do Projeto C.

![Rastreamento de setembro](exemplos/02-malha-completa/rastreamento_set.png)

## O que ainda não faz

- usar dados reais (todos os exemplos são fictícios);
- separar duas causas que caem no mesmo mês em ramos diferentes: `rastrear` segue um caminho só (use `impacto_no_topo` para ver todos);
- validar empiricamente se os indicadores escolhidos medem o que dizem medir;
- tratar eventos não equiprováveis ou atualizar probabilidades com novos dados (abordagem bayesiana, citada no artigo como trabalho futuro);
- prever o próximo valor: a tendência do artigo é a média do período, não uma regressão.

## Referências

- SANTOS, Edson Pereira. **Ohana Methodology Guide**: o guia oficial da Metodologia Ohana. Versão 1.0. 2026. DOI: [10.5281/zenodo.21331238](https://doi.org/10.5281/zenodo.21331238). Disponível em [ohanamethodology.org](https://www.ohanamethodology.org).
- SANTOS, Edson Pereira. **Metodologia Ohana - Criando Equipes de Alta Performance**. Versão revisada, 2026. Preprint. DOI: [10.29327/7887619](https://doi.org/10.29327/7887619).
- Primeira versão do artigo: 2022, DOI [10.29327/764906](https://doi.org/10.29327/764906).

Para citar este repositório, use o botão "Cite this repository" do GitHub (arquivo [CITATION.cff](CITATION.cff)).

## Autor

Edson Pereira Santos, gerente de TI e mestrando em Engenharia de Software. [edson.eti.br](https://www.edson.eti.br) · ORCID [0000-0003-2296-396X](https://orcid.org/0000-0003-2296-396X)

## Licença

MIT. Veja [LICENSE](LICENSE).

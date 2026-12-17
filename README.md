# Pulso • Análise de vendas

![Python](https://img.shields.io/badge/Python-3.12-315a80) [![MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-00796b)](LICENSE)

Como comparar três lojas de bebidas sem confundir itens com pedidos? O painel reúne receita, custos, sazonalidade e mix em seis páginas. Todos os dados são sintéticos.

**Resultados da simulação** • 146.051 itens entre janeiro de 2024 e dezembro de 2025, 87.859 pedidos concluídos e R$ 3.417.678,80 de receita após descontos. A loja Shopping responde por R$ 1.454.918,50. A demanda e o adicional de preço foram programados. Esses resultados não descrevem uma franquia real.

~~~mermaid
flowchart LR
 G[sales.py] --> CSV --> V[Validação]
 V --> W[warehouse.py] --> PG[(PostgreSQL)]
 V --> P[Pandas e NumPy]
 PG --> P --> S[Streamlit e Plotly]
 PG --> B[Power BI]
~~~

## Execução com Docker

Com Make, Python 3, Docker Engine e Compose v2, execute na raiz do clone.

~~~bash
make config  # gera .env uma vez, sem sobrescrever
make up
~~~

Abra [http://127.0.0.1:8501](http://127.0.0.1:8501). Para encerrar preservando volumes, use `docker compose down`.

## Execução local

Use Python 3.12, venv e pip em Linux. Os testes de domínio usam a biblioteca padrão.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
make install
make test
python3 sales.py
make run
~~~

## Demonstração e estrutura

Sem DATABASE_URL, o painel lê o CSV. Para carregar um PostgreSQL dedicado e vazio, configure DATABASE_URL com o driver postgresql+psycopg e execute `python3 warehouse.py`. A carga substitui o snapshot anterior do projeto, incluindo as views sales e monthly. Não use um banco compartilhado. O Compose executa essa carga ao iniciar.

Em Análise de produtos, filtre Shopping e Shake e compare o acumulado ABC. Em Análise temporal, compare pedidos por hora. A meta mensal inicial de R$ 150 mil é ilustrativa e editável. Um filtro por produto recorta a receita dos itens selecionados.

**Arquivos** • sales.py gera e verifica valores em centavos. warehouse.py executa lotes transacionais via SQLAlchemy. sql/schema.sql contém dimensões, fato e views. app.py renderiza o painel. Para abrir analysis.ipynb, instale JupyterLab e nbformat no ambiente e execute `jupyter lab`. Consulte a [implementação Power BI](docs/powerbi.md) e o [dicionário](docs/data.md).

## Validação local

Os três testes passaram em SQLite. Duas cargas reproduziram o mesmo total de itens, receita e custo. Uma falha por chave duplicada reverteu a substituição e preservou os totais anteriores. Cobertura parcial de 130/147 linhas (88,44%) em `sales.py` e `warehouse.py`.

Faltam os testes com PostgreSQL, notebook e Streamlit. O painel Streamlit pode rodar com o CSV no Ubuntu.

### Power BI Desktop

A validação das consultas M, relacionamentos e medidas DAX requer uma máquina compatível com Power BI Desktop. Consulte o [roteiro separado](docs/powerbi.md).

Medição dos testes de domínio com `sys.monitoring` e linhas executáveis do módulo `trace` no CPython 3.14.4. A instalação completa em Python 3.12 e a cobertura com pytest-cov aguardam validação.

## Validação e contribuição

O fluxo [.github/workflows/ci.yml](.github/workflows/ci.yml) está configurado para push e pull request. Em pushes na main ou em tags v*, a publicação no GHCR usa o SHA do commit após os testes e a análise da imagem. A validação de containers e a captura da interface dependem de execução em ambiente com rede e Docker. Consulte [contribuição](CONTRIBUTING.md), [segurança](SECURITY.md) e [alterações](CHANGELOG.md).

Eduardo de Brito Ruas • Engenharia da Computação — Universidade de Brasília (UnB) • [MIT](LICENSE)

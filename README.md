# Sales Analytics Dashboard

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.37-FF4B4B?logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.2-150458?logo=pandas&logoColor=white)
![tests](https://img.shields.io/badge/tests-passing-brightgreen)
![ruff](https://img.shields.io/badge/lint-ruff-261230?logo=ruff&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

Projeto de portfolio de **BI / Data Analytics** que ingere um CSV de vendas,
limpa e analisa os dados com **pandas**, calcula KPIs de negocio e entrega
dois produtos finais:

1. Um **dashboard em Excel** estilizado (XlsxWriter) com KPIs e graficos.
2. Um **dashboard interativo em Streamlit** com filtros e visualizacoes.

Tudo roda **offline** (sem rede): os dados sao gerados sinteticamente de forma
deterministica, o que mantem testes e demonstracoes 100% reproduziveis.

---

## Visao geral

O pipeline segue uma arquitetura limpa, com funcoes puras e testaveis em cada
camada:

- **generate** - gera ~2000 transacoes sinteticas (data, regiao, categoria,
  canal, unidades, preco, receita, segmento) com semente fixa.
- **ingest** - carrega o CSV, faz parsing de datas, coercao de tipos, deriva
  `revenue` quando ausente, remove duplicatas/linhas invalidas e adiciona
  features de tempo.
- **metrics** - KPIs e agregacoes: receita total, por regiao/categoria/mes,
  top produtos, crescimento MoM, ticket medio (AOV) e mix de canais.
- **report** - constroi o dashboard Excel (aba Summary com KPIs + grafico de
  colunas e de barras, alem de abas de detalhe).
- **app** - dashboard Streamlit com cards de KPI, filtros e graficos.

---

## Arquitetura

```mermaid
flowchart LR
    A[generate.py<br/>dados sinteticos] -->|data/sales.csv| B[ingest.py<br/>limpeza pandas]
    B -->|DataFrame limpo| C[metrics.py<br/>KPIs e agregacoes]
    C --> D[report.py<br/>Excel XlsxWriter]
    C --> E[app.py<br/>Streamlit]
    D -->|output/sales_dashboard_*.xlsx| F[(Excel Dashboard)]
    E -->|streamlit run| G[(Painel Interativo)]
```

---

## Estrutura do projeto

```
data-analytics-dashboard/
├── src/
│   └── analytics/
│       ├── __init__.py
│       ├── config.py        # configuracoes (pydantic-settings)
│       ├── generate.py      # gerador de dados sinteticos
│       ├── ingest.py        # ingestao + limpeza (pandas)
│       ├── metrics.py       # KPIs e metricas (funcoes puras)
│       ├── report.py        # dashboard Excel (XlsxWriter)
│       ├── app.py           # dashboard Streamlit
│       └── main.py          # CLI: gera dados + relatorio Excel
├── tests/                   # suite pytest (generate/ingest/metrics/report/app)
├── data/                    # CSV gerado (ignorado pelo git)
├── output/                  # relatorios .xlsx (ignorado pelo git)
├── streamlit_app.py         # entrypoint do Streamlit
├── pyproject.toml           # ruff + pytest + build
├── requirements.txt
├── LICENSE                  # MIT
└── README.md
```

---

## Como executar

### 1. Criar o ambiente virtual e instalar dependencias

```bash
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
```

### 2. Gerar os dados e construir o relatorio Excel

```bash
./.venv/Scripts/python.exe -m analytics.main
```

O arquivo sera gravado em `output/sales_dashboard_<timestamp>.xlsx` e o CSV
em `data/sales.csv`.

### 3. Rodar o dashboard interativo (Streamlit)

```bash
./.venv/Scripts/python.exe -m streamlit run streamlit_app.py
```

> O Streamlit gera o CSV automaticamente caso ele ainda nao exista.

### 4. Rodar testes e lint

```bash
./.venv/Scripts/python.exe -m pytest
./.venv/Scripts/python.exe -m ruff check .
```

---

## Screenshots

> _Placeholder._ Adicione aqui capturas do dashboard Streamlit e da aba
> Summary do Excel (ex.: `docs/streamlit.png` e `docs/excel.png`) apos rodar
> o projeto localmente.

---

## Roadmap

- [ ] Conectar a fontes reais (banco de dados / API) alem do gerador sintetico.
- [ ] Adicionar segmentacao por cliente e analise de coorte / retencao.
- [ ] Previsao de receita (forecast) com modelos de series temporais.
- [ ] Exportacao do dashboard Streamlit para PDF agendado.
- [ ] Pipeline de CI (GitHub Actions) rodando ruff + pytest.
- [ ] Deploy do painel no Streamlit Community Cloud.

---

## Licenca

Distribuido sob a licenca [MIT](LICENSE). (c) 2026 Matheus Raul.

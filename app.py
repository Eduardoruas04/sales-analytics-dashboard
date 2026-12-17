import os

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine

from sales import PATH, export, extract

st.set_page_config(page_title="Pulso • Vendas", layout="wide")


@st.cache_data(ttl=300, show_spinner="Preparando indicadores…")
def snapshot() -> pd.DataFrame:
    if url := os.getenv("DATABASE_URL"):
        return pd.read_sql("SELECT * FROM sales", create_engine(url))
    if not PATH.exists():
        export()
    return pd.DataFrame(extract())


def money(value: float) -> str:
    return f"R$ {value:,.2f}".translate(str.maketrans(",.", ".,"))


try:
    data = snapshot()
except Exception:
    st.error("Falha na leitura. Confira a conexão e execute a carga.")
    st.stop()
pages = ["Visão executiva", "Análise de vendas", "Análise de produtos",
         "Análise financeira", "Análise temporal", "Comparação entre unidades"]
st.sidebar.title("Pulso / BI")
page = pages.index(st.sidebar.radio("Explorar", pages))
data["day"] = pd.to_datetime(data.day)
start, end = data.day.min().date(), data.day.max().date()
period = st.sidebar.date_input("Período", (start, end), start, end)
if len(period) != 2:
    st.info("Escolha o fim do período.")
    st.stop()
data = data[data.day.between(*map(pd.Timestamp, period))]
for column, label in zip(["store", "product", "category", "channel", "payment"],
                         ["Unidade", "Produto", "Categoria", "Canal", "Pagamento"]):
    if values := st.sidebar.multiselect(label, sorted(data[column].unique())):
        data = data[data[column].isin(values)]
st.caption("REDE DE BEBIDAS   /   DADOS SINTÉTICOS")
st.title(pages[page])
paid = data[data.status == "Concluída"].copy()
if paid.empty:
    st.info("Nenhuma venda concluída nessa seleção.")
    st.stop()
paid["Receita"] = paid.total / 100
paid["CMV"] = paid.cost / 100
paid["Lucro"] = paid.Receita - paid.CMV
revenue = paid.Receita.sum()
sales = paid.sale_id.nunique()
profit = paid.Lucro.sum()
metrics = {"Receita líquida": money(revenue), "Ticket médio": money(revenue / sales),
           "Vendas": str(sales), "Itens": str(paid.quantity.sum()),
           "Receita bruta": money(paid.gross.sum()/100), "CMV": money(paid.CMV.sum()),
           "Lucro bruto": money(profit), "Margem": f"{profit/revenue:.1%}" if revenue else "—",
           "Cancelamento": f"{1-sales/data.sale_id.nunique():.1%}"}
for index, (name, value) in enumerate(metrics.items()):
    if index % 3 == 0:
        cards = st.columns(3)
    cards[index % 3].metric(name, value, border=True)
monthly = paid.groupby(pd.Grouper(key="day", freq="MS"))[["Receita", "Lucro", "CMV"]].sum()
monthly.index.name = "Mês"
if page in (0, 3):
    target = st.number_input("Meta mensal para a seleção (R$)", min_value=0., value=150000.)
    monthly["Meta"] = target
    st.plotly_chart(px.line(monthly, y=["Receita", "Meta"] if not page else ["Receita", "CMV", "Lucro"],
                            markers=True, color_discrete_sequence=["#00796b", "#ca6424", "#4958ac"]))
    for months, label in [(1, "Mensal %"), (12, "Anual %")]:
        monthly[label] = monthly.Receita.pct_change(months).replace([np.inf, -np.inf], np.nan)*100
    st.dataframe(monthly.round(2))
    st.caption("Comparações usam os meses filtrados, inclusive períodos parciais.")
elif page == 2:
    ranking = paid.groupby("product").Receita.sum().sort_values(ascending=False).rename_axis("Produto").reset_index()
    share = ranking.Receita.cumsum() / (revenue or 1)
    previous = share.shift(fill_value=0)
    ranking["Classe"] = np.select([previous < .8, previous < .95], ["A", "B"], default="C")
    ranking["Acumulado %"] = share * 100
    st.plotly_chart(px.bar(ranking, x="Produto", y="Receita", color="Classe"))
    st.dataframe(ranking)
else:
    paid["Mês do ano"] = paid.day.dt.month
    for key, label in {1: [("channel", "Canal"), ("payment", "Pagamento")],
                       4: [("hour", "Hora"), ("Mês do ano", "Mês do ano")],
                       5: [("store", "Unidade")]}[page]:
        summary = paid.groupby(key).agg(Receita=("Receita", "sum"), Vendas=("sale_id", "nunique"),
                                        Lucro=("Lucro", "sum")).rename_axis(label).reset_index()
        st.plotly_chart(px.bar(summary, x=label, y="Vendas" if page == 4 else "Receita",
                               text_auto=".3s", color_discrete_sequence=["#00796b"]))
        st.dataframe(summary, hide_index=True)

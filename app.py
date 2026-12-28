import plotly.express as px
import streamlit as st
from src.agent import ask_data_pilot
from src.data_prep import CLEAN_PATH, RAW_PATH, load_clean_sales_data, prepare_sales_data
from src.metrics import receita_mensal, resumo_vendas

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot — Painel e Chat de Vendas")

if CLEAN_PATH.exists():
    df = load_clean_sales_data(CLEAN_PATH)
elif RAW_PATH.exists():
    df = prepare_sales_data(RAW_PATH, CLEAN_PATH)
else:
    st.error("Coloque o arquivo bruto em data/sales.csv para iniciar.")
    st.stop()

modo = st.sidebar.radio("Menu", ["Painel", "Conversa com os Dados"])

if modo == "Painel":
    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    cat_sel = st.selectbox("Filtrar por categoria", categorias)
    categoria_arg = None if cat_sel == "Todas" else cat_sel

    kpi = resumo_vendas(df, categoria=categoria_arg)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Receita Total", f"R$ {kpi['receita_total']:,.2f}")
    c2.metric("Pedidos", kpi["pedidos_concluidos"])
    c3.metric("Ticket Médio", f"R$ {kpi['ticket_medio']:,.2f}")
    c4.metric("Receita / Cliente", f"R$ {kpi['receita_media_por_cliente']:,.2f}")
    c5.metric("Cancelamento", f"{kpi['taxa_cancelamento_pct']:.2f}%")

    serie = receita_mensal(df, categoria=categoria_arg)
    fig = px.bar(serie, x="mes", y="receita", title=f"Receita Mensal ({cat_sel})")
    st.plotly_chart(fig, use_container_width=True)
else:
    pergunta = st.text_input("Pergunte em português (ex.: qual a receita média por cliente?)")
    if st.button("Perguntar") and pergunta.strip():
        try:
            resposta, traces = ask_data_pilot(df, pergunta)
            st.markdown(resposta)
            if traces:
                with st.expander("Ferramentas executadas (auditoria)"):
                    st.json(traces)
        except Exception as exc:
            st.warning(f"Falha temporária no modelo gratuito/rede: {exc}")
import pandas as pd
from src.agent import ask_data_pilot
from src.metrics import resumo_vendas

SAMPLE_DF = pd.DataFrame(
    [
        {"pedido_id": 1, "cliente_id": 10, "data": "2026-01-10", "categoria": "Eletronicos", "status": "concluido", "quantidade": 2, "preco_unitario": 500.0, "receita": 1000.0},
        {"pedido_id": 2, "cliente_id": 11, "data": "2026-01-20", "categoria": "Eletronicos", "status": "cancelado", "quantidade": 1, "preco_unitario": 500.0, "receita": 500.0},
        {"pedido_id": 3, "cliente_id": 10, "data": "2026-02-05", "categoria": "Livros", "status": "concluido", "quantidade": 3, "preco_unitario": 100.0, "receita": 300.0},
    ]
)
SAMPLE_DF["data"] = pd.to_datetime(SAMPLE_DF["data"])


def test_metrics_consistency():
    kpi = resumo_vendas(SAMPLE_DF, categoria="Eletronicos")
    assert kpi["receita_total"] == 1000.0
    assert kpi["pedidos_concluidos"] == 1
    assert kpi["receita_media_por_cliente"] == 1000.0
    assert kpi["taxa_cancelamento_pct"] == 50.0


def test_router_prompts():
    prompts = [
        ("Qual a receita média por cliente em Eletronicos?", "resumo_vendas"),
        ("Mostre a receita por mês de pedidos concluídos", "receita_mensal_tool"),
    ]
    for prompt, expected_tool in prompts:
        _, traces = ask_data_pilot(SAMPLE_DF, prompt)
        used = [t["tool"] for t in traces]
        assert expected_tool in used, f"Falha em '{prompt}': esperado {expected_tool}, veio {used}"
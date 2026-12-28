from typing import Optional
import pandas as pd


def _filter_df(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> pd.DataFrame:
    out = df.copy()
    if categoria and categoria.lower() not in ("todas", "all", "none"):
        out = out[out["categoria"].str.lower() == categoria.strip().lower()]
    if data_inicio:
        out = out[out["data"] >= pd.to_datetime(data_inicio)]
    if data_fim:
        out = out[out["data"] <= pd.to_datetime(data_fim)]
    return out


def resumo_vendas(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> dict:
    base = _filter_df(df, categoria, data_inicio, data_fim)
    total_pedidos = base["pedido_id"].nunique()
    concluidos = base[base["status"].isin(["concluido", "concluído", "pago", "entregue"])]
    cancelados = base[base["status"].isin(["cancelado", "cancelada"])]

    receita_total = float(concluidos["receita"].sum())
    pedidos_concluidos = int(concluidos["pedido_id"].nunique())
    clientes_unicos = int(concluidos["cliente_id"].nunique())
    ticket_medio = float(receita_total / pedidos_concluidos) if pedidos_concluidos else 0.0
    receita_media_cliente = float(receita_total / clientes_unicos) if clientes_unicos else 0.0
    taxa_cancelamento = (
        float((cancelados["pedido_id"].nunique() / total_pedidos) * 100) if total_pedidos else 0.0
    )

    return {
        "receita_total": round(receita_total, 2),
        "pedidos_concluidos": pedidos_concluidos,
        "ticket_medio": round(ticket_medio, 2),
        "clientes_unicos": clientes_unicos,
        "receita_media_por_cliente": round(receita_media_cliente, 2),
        "taxa_cancelamento_pct": round(taxa_cancelamento, 2),
        "filtro_categoria": categoria or "Todas",
        "periodo": f"{data_inicio or 'inicio'} a {data_fim or 'fim'}",
    }


def receita_mensal(
    df: pd.DataFrame,
    categoria: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
) -> pd.DataFrame:
    base = _filter_df(df, categoria, data_inicio, data_fim)
    concluidos = base[base["status"].isin(["concluido", "concluído", "pago", "entregue"])].copy()
    concluidos["mes"] = concluidos["data"].dt.to_period("M").astype(str)
    return concluidos.groupby("mes", as_index=False)["receita"].sum().sort_values("mes")
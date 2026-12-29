"""
Carga do dataset e critérios comuns a todas as análises.

Critérios fixados no relatório executivo (Seção 2 — Dados e critérios):
- pedido atrasado  = entregue em DIA posterior ao prazo estimado (compara datas, não horários);
- avaliação negativa = nota 1 ou 2; quando o pedido tem mais de uma avaliação, vale a mais recente;
- recompra = customer_unique_id com 2 ou mais pedidos distintos;
- ticket médio = soma de price dos itens por pedido, sem frete.

Toda análise importa daqui, para que os números do relatório saiam de uma única definição.
"""
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT = Path(__file__).resolve().parents[1] / "outputs"

DATAS_PEDIDO = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
                "order_delivered_customer_date", "order_estimated_delivery_date"]


def carregar():
    """Lê as tabelas usadas no relatório e devolve um dicionário de DataFrames."""
    d = {
        "orders": pd.read_csv(RAW / "olist_orders_dataset.csv", parse_dates=DATAS_PEDIDO),
        "items": pd.read_csv(RAW / "olist_order_items_dataset.csv", parse_dates=["shipping_limit_date"]),
        "reviews": pd.read_csv(RAW / "olist_order_reviews_dataset.csv",
                               parse_dates=["review_creation_date", "review_answer_timestamp"]),
        "payments": pd.read_csv(RAW / "olist_order_payments_dataset.csv"),
        "customers": pd.read_csv(RAW / "olist_customers_dataset.csv"),
        "sellers": pd.read_csv(RAW / "olist_sellers_dataset.csv"),
        "products": pd.read_csv(RAW / "olist_products_dataset.csv"),
        "categorias": pd.read_csv(RAW / "product_category_name_translation.csv"),
    }
    return d


def reviews_uma_por_pedido(reviews: pd.DataFrame) -> pd.DataFrame:
    """Critério: uma avaliação por pedido, a mais recente."""
    return (reviews.sort_values("review_creation_date")
                   .drop_duplicates("order_id", keep="last")
                   .reset_index(drop=True))


def entregues(orders: pd.DataFrame) -> pd.DataFrame:
    """Pedidos com status 'delivered' e data de entrega conhecida, com as colunas derivadas de atraso."""
    dl = orders[(orders.order_status == "delivered")
                & orders.order_delivered_customer_date.notna()].copy()
    entrega_dia = dl.order_delivered_customer_date.dt.normalize()
    prazo_dia = dl.order_estimated_delivery_date.dt.normalize()
    dl["dias_atraso"] = (entrega_dia - prazo_dia).dt.days          # >0 = atrasado
    dl["atrasado"] = dl.dias_atraso > 0
    dl["lead_time_dias"] = (dl.order_delivered_customer_date - dl.order_purchase_timestamp).dt.days
    dl["prazo_prometido_dias"] = (dl.order_estimated_delivery_date - dl.order_purchase_timestamp).dt.days
    return dl


def pct(x, casas=1):
    return f"{100 * x:.{casas}f}%".replace(".", ",")

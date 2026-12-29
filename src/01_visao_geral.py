"""
01 — Visão geral do negócio (Relatório, Resumo executivo e Seção 2).
Reproduz: volume de pedidos, GMV, ticket médio, pagamento, nota média, avaliações negativas.
"""
import pandas as pd
from criterios import carregar, reviews_uma_por_pedido, pct, OUT

d = carregar()
o, it, pay = d["orders"], d["items"], d["payments"]
r = reviews_uma_por_pedido(d["reviews"])

linhas = []
linhas.append(f"Pedidos: {len(o):,} | período {o.order_purchase_timestamp.min():%d/%m/%Y} a {o.order_purchase_timestamp.max():%d/%m/%Y}")
gmv = it.groupby("order_id").agg(produtos=("price", "sum"), frete=("freight_value", "sum"))
linhas.append(f"GMV produtos: R$ {gmv.produtos.sum():,.0f} | frete: R$ {gmv.frete.sum():,.0f} | frete/produtos: {pct(gmv.frete.sum()/gmv.produtos.sum())}")
linhas.append(f"Ticket médio (sem frete): R$ {gmv.produtos.mean():.2f} | com frete: R$ {(gmv.produtos+gmv.frete).mean():.2f}")
linhas.append(f"Pagamento: {pay.payment_type.value_counts(normalize=True).round(3).to_dict()}")
cc = pay[pay.payment_type == "credit_card"]
linhas.append(f"Cartão: {cc.payment_installments.mean():.1f} parcelas em média; parcelado (>1x): {pct((cc.payment_installments>1).mean())}")
linhas.append(f"Avaliações (1 por pedido): {len(r):,} | com comentário: {r.review_comment_message.notna().sum():,} ({pct(r.review_comment_message.notna().mean())})")
linhas.append(f"Nota média: {r.review_score.mean():.2f} | nota 5: {pct((r.review_score==5).mean())} | negativas (1–2): {(r.review_score<=2).sum():,} ({pct((r.review_score<=2).mean())})")
o["mes"] = o.order_purchase_timestamp.dt.to_period("M")
mv = o.groupby("mes").size()
linhas.append(f"Pedidos jan–ago/2017: {mv.loc['2017-01':'2017-08'].sum():,} | jan–ago/2018: {mv.loc['2018-01':'2018-08'].sum():,} | média mensal 2018: {mv.loc['2018-01':'2018-08'].mean():,.0f}")

txt = "## 01 · Visão geral do negócio\n\n" + "\n".join(f"- {l}" for l in linhas) + "\n"
print(txt)
(OUT / "01_visao_geral.md").write_text(txt, encoding="utf-8")

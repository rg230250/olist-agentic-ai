"""
04 — Retenção e recompra (Relatório, Seção 3.4; Agente de Atendimento e Pós-Venda).
Reproduz: taxa de recompra, recompra de quem teve a primeira compra atrasada, concentração de vendedores,
e as ordens de grandeza usadas em "Impacto esperado" (Seção 8).
Gera: figuras/04_hoje_vs_meta.png
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from criterios import carregar, reviews_uma_por_pedido, entregues, pct, OUT

d = carregar()
o, it, c = d["orders"], d["items"], d["customers"]
r = reviews_uma_por_pedido(d["reviews"])
L = []

# --- recompra
oc = o.merge(c, on="customer_id")
n = oc.groupby("customer_unique_id").order_id.nunique()
L.append(f"Clientes únicos: {len(n):,} | com 2+ pedidos: {(n>1).sum():,} ({pct(n.gt(1).mean())}) | pedidos de recompradores: {pct(n[n>1].sum()/n.sum())} | pedidos por cliente: {n.mean():.2f}")

# --- recompra x atraso na 1ª compra
dl = entregues(o).merge(c[["customer_id", "customer_unique_id"]], on="customer_id")
primeira = dl.sort_values("order_purchase_timestamp").drop_duplicates("customer_unique_id", keep="first")
primeira = primeira.merge(n.rename("n_pedidos"), left_on="customer_unique_id", right_index=True)
rec = primeira.groupby("atrasado").n_pedidos.apply(lambda s: (s > 1).mean())
L.append(f"Recompra quando a 1ª compra chegou no prazo: {pct(rec[False])} | atrasada: {pct(rec[True])}")

# --- recompra x nota
rn = (r.merge(oc[["order_id", "customer_unique_id", "order_purchase_timestamp"]], on="order_id")
        .sort_values("order_purchase_timestamp").drop_duplicates("customer_unique_id", keep="first")
        .merge(n.rename("n_pedidos"), left_on="customer_unique_id", right_index=True))
L.append("Recompra por nota da 1ª avaliação do cliente (%): " + rn.groupby("review_score").n_pedidos.apply(lambda s: round(100 * (s > 1).mean(), 1)).to_dict().__str__())

# --- vendedores
sv = it.groupby("seller_id").agg(receita=("price", "sum"), pedidos=("order_id", "nunique")).sort_values("receita", ascending=False)
acum = sv.receita.cumsum() / sv.receita.sum()
L.append(f"Vendedores: {len(sv):,} | geram 80% da receita: {(acum<=0.8).sum()+1} ({pct(((acum<=0.8).sum()+1)/len(sv),0)}) | com menos de 10 pedidos: {pct((sv.pedidos<10).mean(),0)}")

# --- ordens de grandeza (Seção 8 do relatório)
ticket = it.groupby("order_id").price.sum().mean()
clientes = len(n); rec_hoje = n.gt(1).mean(); rec_meta = 0.05
L.append(f"Ticket médio sem frete: R$ {ticket:.2f}")
L.append(f"Recompra {pct(rec_hoje)} → {pct(rec_meta,0)}: +{int(clientes*(rec_meta-rec_hoje)):,} clientes recorrentes ≈ R$ {clientes*(rec_meta-rec_hoje)*ticket:,.0f}")
dlr = dl.merge(r[["order_id", "review_score"]], on="order_id")
neg_prazo = (dlr[~dlr.atrasado].review_score <= 2).mean(); neg_atr = (dlr[dlr.atrasado].review_score <= 2).mean()
reduz = int(len(dl) * (dl.atrasado.mean() - 0.04))
L.append(f"Atraso {pct(dl.atrasado.mean())} → 4%: {reduz:,} pedidos atrasados a menos ≈ {int(reduz*(neg_atr-neg_prazo)):,} avaliações negativas a menos")
com_texto = r.review_comment_message.notna().sum()
L.append(f"Leitura de comentários: {com_texto:,} × 2 min = {com_texto*2/60:,.0f} h; automatizar 70% ≈ {com_texto*2/60*0.7:,.0f} h poupadas")

# --- figura hoje x meta (indicadores do Agente de Atendimento e Pós-Venda)
ACC, MUTED, GRAY = "#1F6FEB", "#bdbdbd", "#6b6b6b"
m = r.merge(o, on="order_id"); resp = (m.review_answer_timestamp - m.review_creation_date).dt.total_seconds() / 86400
antes = (dl.merge(r[["order_id", "review_creation_date"]], on="order_id"))
antes_pct = (antes.review_creation_date.dt.normalize() < antes.order_delivered_customer_date.dt.normalize()).mean()
painel = [("Tempo até a 1ª resposta", f"{resp.mean():.1f} dias", "1 hora", resp.mean(), 1 / 24),
          ("Avaliações antes da entrega", pct(antes_pct), "2%", 100 * antes_pct, 2),
          ("Clientes que compram de novo", pct(rec_hoje), "5%", 100 * rec_hoje, 5)]
fig, axes = plt.subplots(1, 3, figsize=(9, 3), dpi=200)
for ax, (t, l0, l1, v0, v1) in zip(axes, painel):
    b = ax.bar(["Hoje", "Meta 12 m"], [v0, v1], color=[MUTED, ACC], width=0.55); top = max(v0, v1)
    for bar, lab in zip(b, [l0, l1]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + top * 0.04, lab, ha="center", fontsize=10, fontweight="bold")
    ax.set_ylim(0, top * 1.3); ax.set_yticks([]); [ax.spines[k].set_visible(False) for k in ["top", "right", "left"]]
    ax.set_title(t, fontsize=9, color=GRAY)
plt.tight_layout(); plt.savefig(OUT / "figuras" / "04_hoje_vs_meta.png"); plt.close()

txt = "## 04 · Retenção, recompra e ordens de grandeza\n\n" + "\n".join(f"- {l}" for l in L) + "\n"
print(txt)
(OUT / "04_retencao.md").write_text(txt, encoding="utf-8")

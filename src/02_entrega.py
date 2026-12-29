"""
02 — Entrega e logística (Relatório, Seção 3, 3.2 e 3.3; Agente de Logística).
Reproduz: % atraso, nota por faixa de atraso, negativas no prazo vs atrasado, etapas do lead time,
prazo prometido vs real, postagem fora do limite, vendedores crônicos, atraso por UF, atraso por mês.
Gera: figuras/02_nota_por_atraso.png, 02_negativas_prazo_vs_atraso.png, 02_atraso_por_mes.png
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from criterios import carregar, reviews_uma_por_pedido, entregues, pct, OUT

d = carregar()
o, it, c, s = d["orders"], d["items"], d["customers"], d["sellers"]
r = reviews_uma_por_pedido(d["reviews"])[["order_id", "review_score"]]
dl = entregues(o)
L = []

# --- atraso geral
L.append(f"Pedidos entregues com data: {len(dl):,}")
L.append(f"Atrasados (dia > prazo): {dl.atrasado.sum():,} ({pct(dl.atrasado.mean())}) | atraso médio entre atrasados: {dl.loc[dl.atrasado,'dias_atraso'].mean():.1f} dias")
L.append(f"Lead time médio: {dl.lead_time_dias.mean():.1f} dias | prazo prometido médio: {dl.prazo_prometido_dias.mean():.1f} dias")
antes = -dl.dias_atraso
L.append(f"Chegam antes do prazo: {pct((antes>0).mean())}, em média {antes[antes>0].mean():.1f} dias antes")

# --- etapas
aprov_h = (dl.order_approved_at - dl.order_purchase_timestamp).dt.total_seconds() / 3600
v2t = (dl.order_delivered_carrier_date - dl.order_approved_at).dt.days
t2c = (dl.order_delivered_customer_date - dl.order_delivered_carrier_date).dt.days
L.append(f"Etapas (média): aprovação {aprov_h.mean():.1f} h | vendedor→transportadora {v2t.mean():.1f} d | transportadora→cliente {t2c.mean():.1f} d")

# --- atraso x nota
m = dl.merge(r, on="order_id")
L.append(f"Nota média no prazo: {m[~m.atrasado].review_score.mean():.2f} | atrasado: {m[m.atrasado].review_score.mean():.2f}")
L.append(f"Nota 1–2 no prazo: {pct((m[~m.atrasado].review_score<=2).mean())} | atrasado: {pct((m[m.atrasado].review_score<=2).mean())}")
m["faixa"] = pd.cut(m.dias_atraso, [-999, 0, 3, 7, 15, 999], labels=["No prazo", "1–3 dias", "4–7 dias", "8–15 dias", ">15 dias"])
faixa = m.groupby("faixa", observed=True).review_score.agg(["mean", "count"]).round(2)
L.append("Nota por faixa de atraso:\n" + faixa.to_string())

# --- postagem e vendedores
x = it.merge(o[["order_id", "order_delivered_carrier_date"]], on="order_id").dropna(subset=["order_delivered_carrier_date"])
x["postagem_fora"] = x.order_delivered_carrier_date.dt.normalize() > x.shipping_limit_date.dt.normalize()
L.append(f"Itens postados após a data-limite: {pct(x.postagem_fora.mean())}")
sv = x.groupby("seller_id").agg(n=("order_id", "nunique"), fora=("postagem_fora", "mean"))
L.append(f"Vendedores com 50+ pedidos: {(sv.n>=50).sum()} | com >20% de postagem fora do limite: {((sv.n>=50)&(sv.fora>0.2)).sum()}")

# --- geografia
dls = dl.merge(c, on="customer_id")
uf = dls.groupby("customer_state").agg(pedidos=("order_id", "count"), lead=("lead_time_dias", "mean"), atraso=("atrasado", "mean")).round(3)
L.append(f"Clientes em SP: {pct((c.customer_state=='SP').mean())} | vendedores em SP: {pct((s.seller_state=='SP').mean())}")
L.append("Entrega por UF (SP, RJ, MG e piores):\n" + uf.loc[["SP", "RJ", "MG"]].to_string() + "\n" + uf.sort_values("atraso", ascending=False).head(5).to_string())

# --- picos
dl["mes"] = dl.order_purchase_timestamp.dt.to_period("M")
mes = dl.groupby("mes").agg(pedidos=("order_id", "count"), atraso=("atrasado", "mean"))
mes = mes[mes.pedidos >= 500]
L.append("Atraso por mês (meses com 500+ pedidos):\n" + (mes.atraso * 100).round(1).to_string())

# --- figuras
ACC, MUTED, RED, GRAY = "#1F6FEB", "#bdbdbd", "#C0392B", "#6b6b6b"
fig, ax = plt.subplots(figsize=(7.5, 3.2), dpi=200)
b = ax.bar(faixa.index.astype(str), faixa["mean"], color=[ACC] + [MUTED] * 4, width=0.6)
for bar, v in zip(b, faixa["mean"]):
    ax.text(bar.get_x() + bar.get_width() / 2, v + 0.08, f"{v:.2f}".replace(".", ","), ha="center", fontsize=10, fontweight="bold")
ax.set_ylim(0, 5); ax.set_yticks([]); [ax.spines[k].set_visible(False) for k in ["top", "right", "left"]]
ax.set_xlabel("Atraso em relação ao prazo prometido (dias corridos)", fontsize=9, color=GRAY)
ax.set_title("Nota média por faixa de atraso", fontsize=10, loc="left")
plt.tight_layout(); plt.savefig(OUT / "figuras" / "02_nota_por_atraso.png"); plt.close()

fig, ax = plt.subplots(figsize=(3.6, 3.2), dpi=200)
vals = [100 * (m[~m.atrasado].review_score <= 2).mean(), 100 * (m[m.atrasado].review_score <= 2).mean()]
b = ax.bar(["No prazo", "Atrasado"], vals, color=[MUTED, RED], width=0.55)
for bar, v in zip(b, vals):
    ax.text(bar.get_x() + bar.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center", fontsize=11, fontweight="bold")
ax.set_ylim(0, 75); ax.set_yticks([]); [ax.spines[k].set_visible(False) for k in ["top", "right", "left"]]
ax.set_title("Avaliações nota 1 ou 2", fontsize=9.5, color=GRAY)
plt.tight_layout(); plt.savefig(OUT / "figuras" / "02_negativas_prazo_vs_atraso.png"); plt.close()

fig, ax = plt.subplots(figsize=(7.5, 3.0), dpi=200)
ax.plot(mes.index.astype(str), mes.atraso * 100, marker="o", color=ACC)
ax.axhline(100 * dl.atrasado.mean(), color=GRAY, ls="--", lw=1); ax.text(0, 100 * dl.atrasado.mean() + 0.5, f"média {pct(dl.atrasado.mean())}", fontsize=8, color=GRAY)
ax.set_ylabel("% de pedidos atrasados", fontsize=9); ax.tick_params(axis="x", rotation=60, labelsize=8)
[ax.spines[k].set_visible(False) for k in ["top", "right"]]
ax.set_title("Pedidos atrasados por mês de compra", fontsize=10, loc="left")
plt.tight_layout(); plt.savefig(OUT / "figuras" / "02_atraso_por_mes.png"); plt.close()

txt = "## 02 · Entrega e logística\n\n" + "\n".join(f"- {l}" if "\n" not in l else f"- {l.splitlines()[0]}\n```\n" + "\n".join(l.splitlines()[1:]) + "\n```" for l in L) + "\n"
print(txt)
(OUT / "02_entrega.md").write_text(txt, encoding="utf-8")

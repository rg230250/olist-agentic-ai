"""
03 — Avaliações e atendimento (Relatório, Seção 3.1; Agentes de Reviews e de Atendimento e Pós-Venda).
Reproduz: temas das reclamações por palavra-chave, tempo de resposta à avaliação, avaliações de pedidos
não entregues, piores categorias, exemplos de comentários.
Gera: figuras/03_temas_reclamacoes.png

Nota metodológica: a classificação por palavras-chave abaixo é a usada na seção do Agente de Atendimento
(um comentário pode cair em mais de um tema). O relatório técnico (Alberto) usa UM tema principal por
comentário combinado com o status do pedido, o que dá percentuais diferentes (ex.: 41% entrega, 3,8%
falta de retorno). As duas contagens dimensionam o problema; a classificação definitiva é o próprio Agente de Reviews.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from criterios import carregar, reviews_uma_por_pedido, pct, OUT

d = carregar()
o, it, pr, cat = d["orders"], d["items"], d["products"], d["categorias"]
r = reviews_uma_por_pedido(d["reviews"])
L = []

# --- tempo de resposta
m = r.merge(o, on="order_id")
m["resposta_dias"] = (m.review_answer_timestamp - m.review_creation_date).dt.total_seconds() / 86400
L.append(f"Tempo até a Olist responder a avaliação: média {m.resposta_dias.mean():.1f} d | mediana {m.resposta_dias.median():.1f} d | >3 d: {pct((m.resposta_dias>3).mean(),0)} | >7 d: {pct((m.resposta_dias>7).mean(),0)}")
L.append(f"Tempo médio por nota (1→5): {m.groupby('review_score').resposta_dias.mean().round(2).tolist()} — sem priorização por gravidade")

# --- pedidos não entregues / antes da entrega
nd = m[m.order_status != "delivered"]
L.append(f"Avaliações de pedidos não entregues: {len(nd):,} | nota 1: {pct((nd.review_score==1).mean(),0)}")
dl = m[(m.order_status == "delivered") & m.order_delivered_customer_date.notna()]
antes = dl.review_creation_date.dt.normalize() < dl.order_delivered_customer_date.dt.normalize()
L.append(f"Avaliações escritas ANTES da entrega (pedidos entregues): {antes.sum():,} ({pct(antes.mean())}) | nota média delas: {dl[antes].review_score.mean():.2f}")

# --- temas por palavra-chave (multi-rótulo)
neg = r[(r.review_score <= 2) & r.review_comment_message.notna()].review_comment_message.str.lower()
L.append(f"Comentários negativos (nota 1–2 com texto): {len(neg):,}")
TEMAS = {
    "Entrega / não recebi": r"não receb|nao receb|não chegou|nao chegou|entreg|prazo|atras",
    "Atendimento / sem retorno": r"atendimento|contato|resposta|ninguém|ninguem|retorno",
    "Devolução / reembolso": r"devol|reembols|estorno|dinheiro",
    "Chegou incompleto": r"faltando|falta|incompleto|só veio|so veio|apenas um|somente um",
    "Qualidade do produto": r"qualidade|ruim|péssim|pessim|horr",
    "Produto errado": r"errad|diferente|outro produto|não era|nao era",
    "Defeito / quebrado": r"defeito|quebrad|danific|avari|não funciona|nao funciona",
}
temas = {k: neg.str.contains(v).mean() for k, v in TEMAS.items()}
L.append("Temas citados (um comentário pode citar mais de um):\n" + "\n".join(f"  {k}: {pct(v)}" for k, v in temas.items()))

# --- exemplos
ex = neg[neg.str.contains(r"contato|retorno|respond")].head(5).tolist()
L.append("Exemplos de comentários sobre falta de retorno:\n" + "\n".join(f'  "{t[:140]}"' for t in ex))

# --- categorias
ic = it.merge(pr[["product_id", "product_category_name"]], on="product_id").merge(cat, on="product_category_name", how="left")
cr = ic.merge(r[["order_id", "review_score"]], on="order_id").groupby("product_category_name_english").review_score.agg(["mean", "count"])
L.append("Piores categorias com 500+ avaliações:\n" + cr[cr["count"] >= 500].sort_values("mean").head(5).round(2).to_string())

# --- figura
ACC, MUTED = "#1F6FEB", "#bdbdbd"
labels = list(temas.keys())[::-1]; vals = [100 * temas[k] for k in labels]
fig, ax = plt.subplots(figsize=(7.5, 3.6), dpi=200)
b = ax.barh(labels, vals, color=[ACC if "Atendimento" in l else MUTED for l in labels], height=0.62)
for bar, v in zip(b, vals):
    ax.text(v + 0.8, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%".replace(".", ","), va="center", fontsize=9)
ax.set_xlim(0, 56); ax.set_xticks([]); [ax.spines[k].set_visible(False) for k in ["top", "right", "bottom"]]
ax.tick_params(axis="y", length=0, labelsize=9)
ax.set_title(f"Temas citados nos {len(neg):,} comentários com nota 1 ou 2", fontsize=10, loc="left")
plt.tight_layout(); plt.savefig(OUT / "figuras" / "03_temas_reclamacoes.png"); plt.close()

txt = "## 03 · Avaliações e atendimento\n\n" + "\n".join(f"- {l}" if "\n" not in l else f"- {l.splitlines()[0]}\n```\n" + "\n".join(l.splitlines()[1:]) + "\n```" for l in L) + "\n"
print(txt)
(OUT / "03_reviews_atendimento.md").write_text(txt, encoding="utf-8")

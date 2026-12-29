"""
06 — Limite móvel de alerta semanal (Relatório, Seção 3.4 e Agente de Reviews, modo agregado).

Pergunta: um alerta simples teria antecipado a crise de março de 2018?

Método:
- avaliações negativas (nota 1 ou 2, uma por pedido) somadas por semana, pela data da avaliação
  (semanas encerradas no domingo);
- limite móvel da semana = média das 8 semanas anteriores + 2 desvios-padrão dessas 8 semanas;
  a régua acompanha o crescimento do negócio, o que um limite fixo não faz;
- alerta quando o volume da semana passa do limite. Só semanas com 8 anteriores completas são avaliáveis;
- comparação: limite fixo = média semanal de negativas de 2017 (a régua que um painel comum usaria).
Gera: outputs/06_alerta_semanal.md e outputs/figuras/06_alerta_semanal.png
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from criterios import carregar, reviews_uma_por_pedido, OUT

d = carregar()
r = reviews_uma_por_pedido(d["reviews"])
neg = r[r.review_score <= 2].copy()
neg["semana"] = neg.review_creation_date.dt.to_period("W-SUN").dt.end_time.dt.normalize()
todas = r.assign(semana=r.review_creation_date.dt.to_period("W-SUN").dt.end_time.dt.normalize())

sem = todas.groupby("semana").size().rename("avaliacoes").to_frame()
sem["negativas"] = neg.groupby("semana").size()
sem = sem.fillna(0).astype(int)
# descarta semanas marginais do início e do fim da série (volume muito baixo)
sem = sem[(sem.index >= "2017-01-08") & (sem.index <= "2018-08-26")]

med8 = sem.negativas.shift(1).rolling(8).mean()
sd8 = sem.negativas.shift(1).rolling(8).std()
sem["limite_movel"] = (med8 + 2 * sd8).round(0)
sem["alerta"] = sem.negativas > sem.limite_movel
aval = sem[sem.limite_movel.notna()]

ano17 = sem[(sem.index >= "2017-01-01") & (sem.index <= "2017-12-31")].negativas
limite_fixo = ano17.mean()
sem["alerta_fixo"] = sem.negativas > limite_fixo

L = []
L.append(f"Semanas avaliáveis (com 8 anteriores): {len(aval)} | semanas com alerta pelo limite móvel: {int(aval.alerta.sum())}")
L.append(f"Limite fixo (média de 2017 = {limite_fixo:.0f} negativas/semana): alertas em {int(sem.loc[aval.index, 'alerta_fixo'].sum())} semanas, quase sempre por crescimento e não por crise")
marco = aval.loc["2018-02-25":"2018-04-08", ["negativas", "limite_movel", "alerta"]]
L.append("Fevereiro–abril de 2018 (semana encerrada em / negativas / limite / alerta):\n" + marco.to_string())
primeiras = aval[aval.alerta & (aval.index >= "2018-02-01") & (aval.index <= "2018-04-30")].index
if len(primeiras):
    L.append(f"Primeiro alerta da crise de 2018: semana encerrada em {primeiras[0]:%d/%m/%Y}; pico: {aval.loc['2018-02-01':'2018-04-30'].negativas.idxmax():%d/%m/%Y} com {aval.loc['2018-02-01':'2018-04-30'].negativas.max()} negativas")
L.append("Semanas com alerta (limite móvel):\n" + aval[aval.alerta][["negativas", "limite_movel"]].to_string())

# ---------- figura
ACC, RED, GRAY = "#1F6FEB", "#C0392B", "#6b6b6b"
fig, ax = plt.subplots(figsize=(11, 4.6), dpi=160)
ax.plot(sem.index, sem.negativas, color=ACC, lw=1.8, label="Avaliações negativas por semana")
ax.plot(sem.index, sem.limite_movel, color=GRAY, lw=1.2, ls="--", label="Limite móvel (média 8 sem. + 2 DP)")
al = sem[sem.alerta]
ax.scatter(al.index, al.negativas, color=RED, s=28, zorder=5, label=f"Alerta ({len(al)} semanas)")
ax.axhline(limite_fixo, color=GRAY, lw=0.8, ls=":", label=f"Limite fixo na média de 2017 ({limite_fixo:.0f})")
ax.set_title("Um alerta semanal teria visto a crise de março de 2018 duas semanas antes do pico", loc="left", fontsize=12, color="#0B2545", fontweight="bold")
ax.set_ylabel("negativas por semana"); ax.grid(axis="y", alpha=0.3); ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=8, loc="upper left")
fig.text(0.01, 0.01, "Fonte: elaborado pelo grupo com dados da Olist (2018). Nota 1–2, uma avaliação por pedido, semanas encerradas no domingo.", fontsize=7, color=GRAY)
fig.tight_layout(rect=(0, 0.03, 1, 1))
(OUT / "figuras").mkdir(exist_ok=True)
fig.savefig(OUT / "figuras" / "06_alerta_semanal.png")

texto = "## 06 — Limite móvel de alerta semanal\n\n" + "\n\n".join(L) + "\n"
(OUT / "06_alerta_semanal.md").write_text(texto, encoding="utf-8")
print(texto)

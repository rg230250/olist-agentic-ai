"""
05 — Simulação do Agente de Logística (Relatório Fase 1, Seção 5.1; Fase 2, Seção 5.1).

Pergunta: com as regras propostas, quantos atrasos o agente teria reconhecido ANTES de o prazo
prometido vencer, e a que custo em alarmes falsos?

Método (o mesmo descrito no relatório):
- referências de trânsito (p80 e p90 em dias, da postagem à entrega) calculadas por rota
  UF do vendedor -> UF do cliente com os pedidos ENTREGUES EM 2017; rotas com menos de 30 entregas
  usam a referência geral de 2017. As referências ficam congeladas: nada de 2018 entra nelas;
- pedidos avaliados: aprovados entre 01/01/2018 e 31/08/2018, entregues e com data de entrega;
- o agente "roda" uma vez por dia e só usa o que se sabia naquele dia:
    sinal 1  despacho_atrasado : dia > data-limite de postagem e o vendedor ainda não postou;
    sinal 2  risco_de_atraso   : postado, e dias em trânsito > p80 da rota (o p90 é mostrado como
                                 variante conservadora: menos alarmes, menos atrasos reconhecidos);
  o pedido é considerado "sinalizado" na primeira data em que um sinal dispara, desde que essa
  data seja anterior ou igual ao dia prometido ao cliente (depois disso o atraso já é fato);
- recall  = atrasados sinalizados a tempo / atrasados;
  precisão = atrasados sinalizados / todos os sinalizados;
  antecipação = dias entre a sinalização e o dia prometido, mediana entre os acertos.

A simulação mede a capacidade de RECONHECER o risco, não o efeito das ações do agente.
Nota: o relatório da Fase 1 citou 81,3% / 26,2% / 7 dias sobre 50.748 pedidos, de uma primeira versão
da simulação com recorte ligeiramente diferente. Esta implementação pública é a referência a partir da
Fase 2; a conclusão é a mesma: reconhece a maioria dos atrasos, e a maior parte dos alarmes não vira atraso.
Gera: outputs/05_simulacao_logistica.md
"""
import pandas as pd
import numpy as np
from criterios import carregar, entregues, pct, OUT

d = carregar()
o, it, c, s = d["orders"], d["items"], d["customers"], d["sellers"]
L = []

# ---------- rota por pedido (UF do vendedor do 1º item -> UF do cliente) e data-limite de postagem
first_item = it.sort_values("order_item_id").drop_duplicates("order_id")[["order_id", "seller_id"]]
limite = it.groupby("order_id").shipping_limit_date.min().rename("limite_postagem")
base = (o.merge(c[["customer_id", "customer_state"]], on="customer_id")
          .merge(first_item, on="order_id")
          .merge(s[["seller_id", "seller_state"]], on="seller_id")
          .merge(limite, on="order_id"))
base["rota"] = base.seller_state + "->" + base.customer_state

# ---------- referências congeladas com 2017
dl = entregues(base)
dl["transito_dias"] = (dl.order_delivered_customer_date.dt.normalize() - dl.order_delivered_carrier_date.dt.normalize()).dt.days
ref17 = dl[(dl.order_purchase_timestamp.dt.year == 2017) & dl.transito_dias.notna() & (dl.transito_dias >= 0)]
geral = ref17.transito_dias.quantile([0.8, 0.9])
por_rota = ref17.groupby("rota").transito_dias.agg(n="count", p80=lambda x: x.quantile(0.8), p90=lambda x: x.quantile(0.9))
por_rota = por_rota[por_rota.n >= 30]
L.append(f"Referência geral 2017: p80 = {geral[0.8]:.0f} dias, p90 = {geral[0.9]:.0f} dias em trânsito | rotas com 30+ entregas em 2017: {len(por_rota)}")

# ---------- universo simulado: aprovados jan–ago/2018, entregues
sim0 = dl[(dl.order_approved_at >= "2018-01-01") & (dl.order_approved_at < "2018-09-01")].copy()
L.append(f"Pedidos simulados (aprovados jan–ago/2018, entregues): {len(sim0):,} | atrasados: {sim0.atrasado.sum():,} ({pct(sim0.atrasado.mean())})")


def simular(q):
    """Roda a simulação diária usando o quantil q (0.8 ou 0.9) da rota como gatilho de trânsito."""
    col = f"p{int(q * 100)}"
    sim = sim0.merge(por_rota[[col]], left_on="rota", right_index=True, how="left")
    sim["ref"] = sim[col].fillna(geral[q])
    prazo = sim.order_estimated_delivery_date.dt.normalize()
    lim = sim.limite_postagem.dt.normalize()
    post = sim.order_delivered_carrier_date.dt.normalize()
    entrega = sim.order_delivered_customer_date.dt.normalize()
    # sinal 1: primeiro dia após o limite sem postagem
    s1 = pd.Series(pd.NaT, index=sim.index)
    cond1 = post.isna() | (post > lim)
    s1[cond1] = lim[cond1] + pd.Timedelta(days=1)
    # sinal 2: primeiro dia em que o trânsito passa da referência (só se ainda não entregue nesse dia)
    s2 = post + pd.to_timedelta(sim.ref + 1, unit="D")
    s2[post.isna() | (s2 >= entrega)] = pd.NaT
    # primeira sinalização; válida só até o dia prometido e antes da entrega
    primeiro = pd.concat([s1, s2], axis=1).min(axis=1)
    valido = primeiro.notna() & (primeiro <= prazo) & (primeiro < entrega)
    sim["sinalizado"] = valido
    sim["antecipacao"] = (prazo - primeiro).dt.days.where(valido)
    sim["sinal"] = np.where(~valido, "-", np.where(s1.eq(primeiro) & valido, "despacho_atrasado", "risco_de_atraso"))
    tp = (sim.sinalizado & sim.atrasado).sum()
    fp = (sim.sinalizado & ~sim.atrasado).sum()
    fn = (~sim.sinalizado & sim.atrasado).sum()
    return sim, tp, fp, fn


for q, rotulo in ((0.8, "REFERÊNCIA (gatilho p80)"), (0.9, "variante conservadora (gatilho p90)")):
    sim, tp, fp, fn = simular(q)
    recall, prec = tp / (tp + fn), tp / (tp + fp)
    L.append(f"### {rotulo}")
    L.append(f"Sinalizados antes do prazo: {sim.sinalizado.sum():,} | acertos (atrasaram): {tp:,} | alarmes falsos: {fp:,} | atrasos não sinalizados: {fn:,}")
    L.append(f"RECALL (atrasos reconhecidos a tempo): {pct(recall)} | PRECISÃO (sinalizados que atrasaram): {pct(prec)} | "
             f"antecipação mediana entre os acertos: {sim.loc[sim.sinalizado & sim.atrasado, 'antecipacao'].median():.0f} dias antes do prazo")
    L.append("Por tipo de sinal (entre sinalizados):\n" + sim[sim.sinalizado].groupby("sinal").agg(n=("order_id", "count"), atrasaram=("atrasado", "mean")).round(3).to_string())

L.append("Leitura: com o gatilho p80 o agente reconhece a grande maioria dos atrasos com quase uma semana de antecedência, "
         "mas dois em cada três pedidos sinalizados chegam no prazo. Por isso o piloto começa pela fila interna da operação, "
         "onde um alarme falso custa pouco, e não por avisos ao cliente.")

texto = "## 05 — Simulação do Agente de Logística\n\n" + "\n\n".join(L) + "\n"
(OUT / "05_simulacao_logistica.md").write_text(texto, encoding="utf-8")
print(texto)

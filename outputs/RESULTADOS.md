# Resultados reproduzidos

Gerado por `src/run_all.py` a partir dos CSVs em `data/raw/`.

## 01 · Visão geral do negócio

- Pedidos: 99,441 | período 04/09/2016 a 17/10/2018
- GMV produtos: R$ 13,591,644 | frete: R$ 2,251,910 | frete/produtos: 16,6%
- Ticket médio (sem frete): R$ 137.75 | com frete: R$ 160.58
- Pagamento: {'credit_card': 0.739, 'boleto': 0.19, 'voucher': 0.056, 'debit_card': 0.015, 'not_defined': 0.0}
- Cartão: 3.5 parcelas em média; parcelado (>1x): 66,9%
- Avaliações (1 por pedido): 98,673 | com comentário: 40,776 (41,3%)
- Nota média: 4.09 | nota 5: 57,8% | negativas (1–2): 14,495 (14,7%)
- Pedidos jan–ago/2017: 22,968 | jan–ago/2018: 53,991 | média mensal 2018: 6,749

## 02 · Entrega e logística

- Pedidos entregues com data: 96,470
- Atrasados (dia > prazo): 6,534 (6,8%) | atraso médio entre atrasados: 10.6 dias
- Lead time médio: 12.1 dias | prazo prometido médio: 23.4 dias
- Chegam antes do prazo: 91,9%, em média 13.7 dias antes
- Etapas (média): aprovação 10.3 h | vendedor→transportadora 2.3 d | transportadora→cliente 8.9 d
- Nota média no prazo: 4.29 | atrasado: 2.27
- Nota 1–2 no prazo: 9,3% | atrasado: 62,4%
- Nota por faixa de atraso:
```
           mean  count
faixa                 
No prazo   4.29  89443
1–3 dias   3.29   1852
4–7 dias   2.10   1748
8–15 dias  1.67   1601
>15 dias   1.73   1180
```
- Itens postados após a data-limite: 6,0%
- Vendedores com 50+ pedidos: 426 | com >20% de postagem fora do limite: 29
- Clientes em SP: 42,0% | vendedores em SP: 59,7%
- Entrega por UF (SP, RJ, MG e piores):
```
                pedidos    lead  atraso
customer_state                         
SP                40494   8.298   0.045
RJ                12350  14.849   0.121
MG                11354  11.542   0.046
                pedidos    lead  atraso
customer_state                         
AL                  397  24.040   0.214
MA                  717  21.117   0.174
SE                  335  21.030   0.152
PI                  476  18.994   0.139
CE                 1279  20.818   0.138
```
- Atraso por mês (meses com 500+ pedidos):
```
mes
2017-01     2.9
2017-02     3.0
2017-03     4.6
2017-04     6.6
2017-05     3.0
2017-06     3.0
2017-07     2.8
2017-08     2.9
2017-09     4.4
2017-10     4.2
2017-11    12.4
2017-12     7.5
2018-01     5.7
2018-02    14.1
2018-03    19.0
2018-04     4.5
2018-05     6.6
2018-06     1.2
2018-07     3.4
2018-08     6.2
Freq: M
```

## 03 · Avaliações e atendimento

- Tempo até a Olist responder a avaliação: média 3.1 d | mediana 1.7 d | >3 d: 28% | >7 d: 5%
- Tempo médio por nota (1→5): [3.05, 3.0, 2.97, 3.12, 3.21] — sem priorização por gravidade
- Avaliações de pedidos não entregues: 2,841 | nota 1: 71%
- Avaliações escritas ANTES da entrega (pedidos entregues): 4,966 (5,2%) | nota média delas: 1.93
- Comentários negativos (nota 1–2 com texto): 10,838
- Temas citados (um comentário pode citar mais de um):
```
  Entrega / não recebi: 47,8%
  Atendimento / sem retorno: 11,5%
  Devolução / reembolso: 8,3%
  Chegou incompleto: 8,1%
  Qualidade do produto: 7,6%
  Produto errado: 7,3%
  Defeito / quebrado: 5,8%
```
- Exemplos de comentários sobre falta de retorno:
```
  "meu pedido consta como entregue, mas na verdade não foi. e a loja não respondeu meu questionamento sobre a não entrega."
  "estou aguardando o restante da entrega, comprei e paguei 3 perfumes blackcaviar feminino e recebi 1 perfume, preciso de um retorno da empres"
  "não recebi o meu produto e nem fui avisada da falta do item na loja.quando entrei em contato,quase 1 mês depois,é que fiquei sabendo que o p"
  "comprei dois produtos desta loja parceira da lannister e nenhum foi entregue, ja faz mais de dois meses e nem dao retorno ..."
  "não recebi o produto e até o momento não obtivemos retorno em relação a devolução da fatura e pagamento"
```
- Piores categorias com 500+ avaliações:
```
                               mean  count
product_category_name_english             
office_furniture               3.49   1677
bed_bath_table                 3.90  10982
furniture_decor                3.90   8250
computers_accessories          3.93   7782
home_construction              3.94    599
```

## 04 · Retenção, recompra e ordens de grandeza

- Clientes únicos: 96,096 | com 2+ pedidos: 2,997 (3,1%) | pedidos de recompradores: 6,4% | pedidos por cliente: 1.03
- Recompra quando a 1ª compra chegou no prazo: 3,2% | atrasada: 2,7%
- Recompra por nota da 1ª avaliação do cliente (%): {1: 3.2, 2: 3.0, 3: 3.1, 4: 2.8, 5: 3.2}
- Vendedores: 3,095 | geram 80% da receita: 544 (18%) | com menos de 10 pedidos: 59%
- Ticket médio sem frete: R$ 137.75
- Recompra 3,1% → 5%: +1,807 clientes recorrentes ≈ R$ 249,032
- Atraso 6,8% → 4%: 2,675 pedidos atrasados a menos ≈ 1,421 avaliações negativas a menos
- Leitura de comentários: 40,776 × 2 min = 1,359 h; automatizar 70% ≈ 951 h poupadas

## 05 — Simulação do Agente de Logística

Referência geral 2017: p80 = 13 dias, p90 = 18 dias em trânsito | rotas com 30+ entregas em 2017: 93

Pedidos simulados (aprovados jan–ago/2018, entregues): 52,834 | atrasados: 4,079 (7,7%)

### REFERÊNCIA (gatilho p80)

Sinalizados antes do prazo: 10,815 | acertos (atrasaram): 3,420 | alarmes falsos: 7,395 | atrasos não sinalizados: 659

RECALL (atrasos reconhecidos a tempo): 83,8% | PRECISÃO (sinalizados que atrasaram): 31,6% | antecipação mediana entre os acertos: 6 dias antes do prazo

Por tipo de sinal (entre sinalizados):
                      n  atrasaram
sinal                             
despacho_atrasado  2750      0.287
risco_de_atraso    8065      0.326

### variante conservadora (gatilho p90)

Sinalizados antes do prazo: 6,697 | acertos (atrasaram): 2,467 | alarmes falsos: 4,230 | atrasos não sinalizados: 1,612

RECALL (atrasos reconhecidos a tempo): 60,5% | PRECISÃO (sinalizados que atrasaram): 36,8% | antecipação mediana entre os acertos: 5 dias antes do prazo

Por tipo de sinal (entre sinalizados):
                      n  atrasaram
sinal                             
despacho_atrasado  2750      0.287
risco_de_atraso    3947      0.425

Leitura: com o gatilho p80 o agente reconhece a grande maioria dos atrasos com quase uma semana de antecedência, mas dois em cada três pedidos sinalizados chegam no prazo. Por isso o piloto começa pela fila interna da operação, onde um alarme falso custa pouco, e não por avisos ao cliente.

## 06 — Limite móvel de alerta semanal

Semanas avaliáveis (com 8 anteriores): 78 | semanas com alerta pelo limite móvel: 13

Limite fixo (média de 2017 = 114 negativas/semana): alertas em 54 semanas, quase sempre por crescimento e não por crise

Fevereiro–abril de 2018 (semana encerrada em / negativas / limite / alerta):
            negativas  limite_movel  alerta
semana                                     
2018-02-25        297         298.0   False
2018-03-04        240         312.0   False
2018-03-11        319         314.0    True
2018-03-18        408         347.0    True
2018-03-25        563         411.0    True
2018-04-01        378         556.0   False
2018-04-08        445         570.0   False

Primeiro alerta da crise de 2018: semana encerrada em 11/03/2018; pico: 25/03/2018 com 563 negativas

Semanas com alerta (limite móvel):
            negativas  limite_movel
semana                             
2017-03-12         68          61.0
2017-03-19        101          75.0
2017-03-26        108         102.0
2017-08-13        133         128.0
2017-11-12        162         157.0
2017-12-03        203         175.0
2017-12-10        241         204.0
2017-12-17        360         247.0
2017-12-24        492         349.0
2018-03-11        319         314.0
2018-03-18        408         347.0
2018-03-25        563         411.0
2018-08-12        254         247.0

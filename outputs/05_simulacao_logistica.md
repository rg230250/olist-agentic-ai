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

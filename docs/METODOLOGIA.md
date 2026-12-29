# Metodologia e trilha de raciocínio

Este documento registra as etapas intermediárias que levaram do dataset bruto ao diagnóstico e aos três agentes propostos. O objetivo é que um leitor consiga refazer o caminho — e questioná-lo.

## 1. Pergunta de partida

O edital pede: *"Como a Olist poderia utilizar IA Generativa e Agentes de IA para melhorar sua operação e seus indicadores de negócio?"*. Partimos dos dados, não da tecnologia: primeiro medimos onde a operação perde cliente, depois perguntamos onde um agente mudaria o resultado.

## 2. Etapas da análise

| Etapa | O que fizemos | Onde está |
|---|---|---|
| 2.1 Carga e perfil | Leitura das 9 tabelas, contagem de registros, período, status dos pedidos, GMV e ticket | `src/01_visao_geral.py` |
| 2.2 Critérios | Definição única de atraso, avaliação negativa, recompra e ticket, aplicada a todos os scripts | `src/criterios.py` |
| 2.3 Entrega | Taxa de atraso, nota por faixa de atraso, etapas do lead time (aprovação → postagem → transporte), atraso por UF e por mês | `src/02_entrega.py` |
| 2.4 Avaliações | Temas das reclamações por palavras-chave, tempo de resposta da Olist à avaliação, avaliações escritas antes da entrega e de pedidos não entregues | `src/03_reviews_atendimento.py` |
| 2.5 Retenção | Taxa de recompra, recompra × atraso na primeira compra, concentração de receita por vendedor | `src/04_retencao.py` |
| 2.6 Síntese | Tabela "problema → evidência → agente" (Seção 3.5 do relatório) | relatório |
| 2.7 Impacto | Ordens de grandeza aplicando as metas ao volume do período (não são previsões) | `src/04_retencao.py` |
| 2.8 Simulação do Agente de Logística | Referências de trânsito por rota congeladas em 2017; acompanhamento diário dos pedidos de jan–ago/2018 usando só o que se sabia em cada dia; recall, precisão e antecipação | `src/05_simulacao_logistica.py` |
| 2.9 Alerta semanal | Negativas por semana contra limite móvel (média de 8 semanas + 2 DP); comparação com limite fixo | `src/06_alerta_semanal.py` |

## 3. Decisões metodológicas e por quê

- **Atraso por dia, não por hora.** Um pedido entregue às 18h do dia prometido não é atraso para o cliente. Pelo horário o número sobe para 8,1%; adotamos 6,8% e documentamos a diferença.
- **Uma avaliação por pedido.** 551 pedidos têm duas ou mais avaliações; manter todas distorce a média. Vale a mais recente, por ser a opinião final do cliente.
- **Palavras-chave para os temas.** É uma aproximação: 19,8% dos comentários não casam com nenhuma regra, e um comentário pode citar mais de um tema. Serve para dimensionar o problema e é o argumento para um classificador por modelo de linguagem (Agente de Reviews).
- **Tempo de resposta à avaliação como proxy de atendimento.** O dataset não tem registros de atendimento. O único sinal disponível é o intervalo entre a avaliação e a resposta da Olist (`review_answer_timestamp`). Usamos como indicador da linha de base, com essa ressalva explícita; o tempo real de atendimento será medido no piloto.
- **Metas como cenário, não previsão.** Os números de impacto (1.400 negativas a menos, 1.800 clientes recorrentes, R$ 250 mil) aplicam as metas ao volume de 2016–2018. Não há modelo preditivo; o piloto, com grupo de comparação, é o que confirma ou corrige.

## 4. Limitações conhecidas

- O dataset termina em out/2018 e não traz custos, margens, rastreio por volume nem histórico de atendimento.
- Problemas de qualidade: 775 pedidos sem item, 551 com mais de uma avaliação, 189 registros com datas incoerentes, 610 produtos sem categoria, 999 pedidos "enviados" sem entrega há mais de dois meses.
- A análise de temas depende de português informal e abreviado; o classificador por palavras-chave erra em ironia e em negação ("não é ruim").

## 5. Do diagnóstico aos agentes

| Achado | Número | Agente |
|---|---|---|
| Atraso derruba a nota e é previsível a partir do vendedor, da rota e do calendário | 6,8% de atraso; 62% de negativas quando atrasa; 19% em mar/2018 | Logística |
| Ninguém lê os comentários; um terço das reclamações é de produto em pedidos no prazo | 40.776 comentários; 3.091 reclamações de produto no prazo | Reviews |
| O cliente espera dias por resposta e ninguém fala com ele depois da entrega | 3,1 dias; 5,2% avaliam antes de receber; 3,1% recompram | Atendimento e Pós-Venda |

## 5.1 Nota sobre a simulação do Agente de Logística

O relatório da Fase 1 citou 81,3% de atrasos reconhecidos, 26,2% de precisão e 7 dias de antecipação sobre 50.748 pedidos, de uma primeira versão da simulação. A implementação pública (`src/05_simulacao_logistica.py`, gatilho p80) dá 83,8%, 31,6% e 6 dias sobre 52.834 pedidos; a diferença vem do recorte de pedidos (datas incoerentes e pedidos sem item) e do arredondamento das referências por rota. A partir da Fase 2 os relatórios usam os números do script. A conclusão não muda: o agente reconhece a maioria dos atrasos com quase uma semana de antecedência, e dois em cada três alarmes não viram atraso — por isso o piloto começa na fila interna.

## 6. Reprodutibilidade

`python src/run_all.py` regenera `outputs/RESULTADOS.md` e todas as figuras. Qualquer divergência entre o relatório e esse arquivo deve ser tratada como erro do relatório.

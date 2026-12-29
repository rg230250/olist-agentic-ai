# Olist Intelligent Marketplace — Agentes de IA

Repositório do Tech Challenge da Pós-Tech em Agentes de IA (FIAP), Grupo 6.
Contém os scripts, critérios e figuras que sustentam o diagnóstico do relatório executivo, para que qualquer número do relatório possa ser reproduzido a partir do dataset público.

**Integrantes:** Alberto Felipe Friderichs Barros · Caio Felipe Silveira de Souza · Luana Alves Ziravello · Rafael Meneguelo Lopes · Rodrigo Gonçalves

| Fase | Entrega | Documento |
|---|---|---|
| 1 — Oportunidades e visão estratégica | out/2026 | `docs/Relatorio_Executivo_Fase1.docx` |
| 2 — Casos de uso e desenho dos agentes | [data] | `docs/Relatorio_Executivo_Fase2.docx` |

## Como reproduzir

```bash
pip install -r requirements.txt
# baixe o dataset do Kaggle para data/raw/ (ver data/README.md)
cd src && python run_all.py
```

Saída: `outputs/RESULTADOS.md` com todos os indicadores e `outputs/figuras/` com os gráficos usados no relatório.

## Estrutura

```
src/
  criterios.py              carga do dataset e critérios comuns (atraso, avaliação negativa, recompra, ticket)
  01_visao_geral.py         volume, GMV, ticket, pagamento, nota média
  02_entrega.py             atraso, nota × atraso, etapas do lead time, UF, picos mensais
  03_reviews_atendimento.py temas das reclamações, tempo de resposta, avaliações antes da entrega
  04_retencao.py            recompra, concentração de vendedores, ordens de grandeza do impacto
  05_simulacao_logistica.py simulação diária do Agente de Logística (recall, precisão, antecipação)
  06_alerta_semanal.py      limite móvel de alerta semanal de avaliações negativas (Fig. 06)
  run_all.py                executa tudo e consolida RESULTADOS.md
outputs/                    resultados e figuras gerados (versionados para consulta)
data/raw/                   CSVs do Kaggle (não versionados)
docs/                       relatórios entregues e metodologia
```

## Critérios adotados (Seção 2 do relatório)

- **Pedido atrasado:** entregue em dia posterior ao prazo estimado, comparando datas e não horários. Pelo horário, o atraso subiria de 6,8% para 8,1%.
- **Avaliação negativa:** nota 1 ou 2. Quando o pedido tem mais de uma avaliação, vale a mais recente (99.224 → 98.673 avaliações).
- **Tema da reclamação:** classificação por palavras-chave para dimensionar o problema. Dois recortes convivem no projeto: multirrótulo (um comentário pode citar mais de um tema; `03_reviews_atendimento.py`) e tema principal único combinado com o status do pedido (relatório técnico). O classificador definitivo é o próprio Agente de Reviews.
- **Recompra:** `customer_unique_id` com dois ou mais pedidos distintos.
- **Ticket médio:** soma de `price` dos itens por pedido, sem frete.

Detalhes, limitações e a trilha de cada número em `docs/METODOLOGIA.md`.

## Principais resultados reproduzidos

| Indicador | Valor | Script |
|---|---|---|
| Pedidos entregues com atraso | 6,8% (6.534 de 96.470) | 02 |
| Nota média no prazo / atrasado | 4,29 / 2,27 | 02 |
| Avaliações nota 1–2 no prazo / atrasado | 9,3% / 62,4% | 02 |
| Pico de atraso | 19,0% em mar/2018 | 02 |
| Tempo até a Olist responder a avaliação | 3,1 dias (mediana 1,7) | 03 |
| Avaliações escritas antes da entrega | 5,2% | 03 |
| Avaliações de pedidos não entregues | 2.841 (71% nota 1) | 03 |
| Clientes que compram de novo | 3,1% | 04 |
| Vendedores que geram 80% da receita | 544 (18%) | 04 |

## Ferramentas

Python 3.11 · pandas · matplotlib. O painel interativo da Fase 1 está em `docs/`.

## Fase 2

Os scripts 05 e 06 reproduzem a simulação do Agente de Logística e o limite móvel de alerta citados nos relatórios. Os fluxos de funcionamento, casos de uso e prompts dos três agentes estão no relatório da Fase 2 (`docs/`).

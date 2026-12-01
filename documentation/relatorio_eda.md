# Relatório de Análise Exploratória — E-commerce Intelligence

## 1. Objetivo

Analisar dados históricos do e-commerce brasileiro Olist para identificar padrões comerciais, geográficos, comportamentais e logísticos.

**Tecnologia:** Python, Pandas e Matplotlib.

**Fonte:** Brazilian E-Commerce Public Dataset by Olist.

## 2. Indicadores comerciais

| Indicador                  |        Resultado |
| -------------------------- | ---------------: |
| Pedidos entregues          |           96.478 |
| Itens de pedidos entregues |          110.197 |
| Valor dos produtos         | R$ 13.221.498,11 |
| Ticket médio por pedido    |        R$ 137,04 |

O valor dos produtos corresponde à soma dos preços dos itens de pedidos entregues, sem incluir frete. Não representa lucro ou receita contábil.

### Descobertas

- Em novembro de 2017, o valor dos produtos cresceu 52,37% em relação ao mês anterior.
- Nesse mesmo mês, a quantidade de pedidos aumentou 62,77%, enquanto o ticket médio diminuiu 6,39%.
- Em setembro de 2017, o crescimento do valor dos produtos ocorreu apesar da redução na quantidade de pedidos, devido ao aumento do ticket médio.

## 3. Análise de produtos e categorias

As categorias com maior valor de produtos foram:

1. Beleza e saúde — R$ 1.233.131,72.
2. Relógios e presentes — R$ 1.166.176,98.
3. Cama, mesa e banho — R$ 1.023.434,76.

As cinco maiores categorias concentraram aproximadamente 39,83% do valor total dos produtos.

A categoria Relógios e presentes apresentou valor médio por item de R$ 199,04, superior ao de Cama, mesa e banho, de R$ 93,44.

## 4. Análise geográfica

São Paulo apresentou o maior valor de produtos, com R$ 5.067.633,16 e participação de 38,33%.

São Paulo, Rio de Janeiro e Minas Gerais concentraram aproximadamente 63,38% do valor total analisado.

A concentração geográfica observada não permite, isoladamente, concluir quais estados oferecem melhores oportunidades comerciais.

## 5. Clientes e recorrência

| Indicador                                   | Resultado |
| ------------------------------------------- | --------: |
| Clientes únicos com pedidos entregues       |    93.358 |
| Clientes com apenas um pedido entregue      |    90.557 |
| Clientes com dois ou mais pedidos entregues |     2.801 |
| Taxa histórica de recompra                  |     3,00% |
| Máximo de pedidos por cliente               |        15 |

A recorrência foi calculada utilizando `customer_unique_id`, considerando somente pedidos entregues.

A taxa histórica de recompra não é equivalente à retenção por coorte, pois os clientes tiveram períodos diferentes de acompanhamento.

## 6. Análise logística

| Indicador                  |  Resultado |
| -------------------------- | ---------: |
| Entregas com datas válidas |     96.470 |
| Entregas atrasadas         |      6.534 |
| Taxa geral de atraso       |      6,77% |
| Tempo médio de entrega     | 12,56 dias |

### Descobertas

- Alagoas apresentou taxa de atraso de 21,41%, considerando 397 entregas válidas.
- O Rio de Janeiro registrou 1.495 entregas atrasadas e taxa de atraso de 12,11%.
- Roraima apresentou tempo médio de entrega de 29,39 dias, com apenas 41 entregas válidas.
- Tempo médio elevado não implica necessariamente taxa de atraso elevada, pois os prazos estimados variam entre pedidos.

O ranking gráfico de atrasos considerou estados com pelo menos 300 entregas válidas, para reduzir a influência de volumes muito pequenos.

## 7. Qualidade dos dados

Foram identificados:

- 261.831 registros exatamente duplicados na tabela de geolocalização.
- Oito pedidos classificados como entregues sem data efetiva de entrega.
- Valores ausentes em informações de produtos e avaliações.
- 1.537 itens de pedidos entregues sem categoria original.
- 1.559 itens de pedidos entregues sem tradução de categoria.

Essas ocorrências foram registradas para tratamento e validação nas próximas etapas.

Os oito pedidos entregues sem data efetiva foram excluídos apenas dos indicadores que exigem essa data.

## 8. Próximas etapas técnicas

Os resultados da análise exploratória serão utilizados para:

- Definir as tabelas fato e dimensão no PostgreSQL.
- Construir um processo ETL reproduzível com Python.
- Implementar indicadores em SQL.
- Desenvolver dashboards executivos, comerciais, logísticos e de clientes no Power BI.

## 9. Limitações

Os resultados representam exclusivamente os registros históricos disponíveis no dataset Olist.

Não devem ser interpretados como indicadores atuais da empresa.

As análises utilizam predominantemente pedidos com status `delivered`, e as métricas logísticas dependem da disponibilidade de datas válidas.

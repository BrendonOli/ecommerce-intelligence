# E-commerce Intelligence

Projeto de inteligência de negócios aplicado ao comércio eletrônico brasileiro, utilizando a base pública Brazilian E-Commerce Public Dataset by Olist. Integra análise exploratória, engenharia de dados e visualização para investigar vendas, clientes, logística e pagamentos.

## Objetivos

- Construir um pipeline reproduzível de dados brutos até indicadores de negócio.
- Analisar evolução comercial, concentração de categorias, recorrência, desempenho logístico e modalidades de pagamento.
- Disponibilizar um painel interativo com filtros temporais, comparações anuais e tooltips contextualizados.

## Arquitetura

```text
CSV Olist → Python (validação, EDA, ETL) → PostgreSQL (dw → analytics) → Power BI Desktop
```

Tecnologias: Python, pandas, PostgreSQL, DBeaver, VS Code e Power BI Desktop (Windows). PostgreSQL 18.6 foi utilizado no desenvolvimento.

## Fonte de dados

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Arquivos CSV: `olist_orders_dataset`, `olist_order_items_dataset`, `olist_customers_dataset`, `olist_geolocation_dataset`, `olist_sellers_dataset`, `olist_order_payments_dataset`, `olist_order_reviews_dataset`, `olist_products_dataset` e `product_category_name_translation` (todos com extensão `.csv`). A presença de um arquivo na fonte não implica seu uso em todos os indicadores.

## Organização do repositório

Estrutura sugerida; preservar os nomes reais das pastas locais.

```text
ecommerce_intelligence/
├── data/raw/                  # CSVs originais
├── python/                    # scripts ETL e conexão
├── sql/                       # DDL e views analíticas
├── powerbi/                   # relatório PBIX
├── docs/MEMORANDO_TECNICO.md    # regras e métricas
├── .gitignore
└── README.md
```

## Desenvolvimento

### 1. Validação dos dados

Inspeção de tipos, cardinalidade, nulos, duplicidades, chaves e datas. Identificação de pedidos sem entrega e registros sem categoria. A tabela de pedidos contém 99.441 registros; a de itens, 112.650. Foram identificados 96.478 pedidos entregues, dos quais 96.470 têm datas de entrega válidas segundo a validação inicial.

### 2. Análise exploratória

Análise de vendas entregues, evolução mensal, produtos, categorias, estados, recorrência e logística. A granularidade de itens foi preservada para vendas e a de pedidos para indicadores de clientes e logística. O identificador `customer_unique_id` representa o cliente recorrente; `customer_id` identifica o registro de cliente associado ao pedido.

### 3. Banco de dados e ETL

Banco `ecommerce_intelligence`; schema `dw` para dimensões e fatos e `analytics` para views de consumo. Foram desenvolvidas cargas de produto, cliente, vendedor, tempo, vendas e pagamentos, além da estrutura de pedidos utilizada pelas análises. A fato de pagamentos possui chave composta `(order_id, payment_sequential)`; sua view agrega atributos temporais e status de pedido sem multiplicar registros.

### 4. Power BI

| Página                    | Conteúdo                                                                             |
| ------------------------- | ------------------------------------------------------------------------------------ |
| Análise Executiva         | Produtos vendidos, ticket médio, clientes únicos, pedidos entregues e taxa de atraso |
| Vendas e Produtos         | Evolução mensal, top 10 categorias, top 10 produtos e participação por categoria     |
| Clientes e Comportamentos | Clientes únicos, recompra, clientes com 2+ pedidos, frequência e pedidos por cliente |
| Logística e Entregas      | Entregas válidas, no prazo, atrasadas, prazo médio, evolução e distribuição estadual |
| Análise de Pagamentos     | Valor pago, ticket, pedidos pagos, parcelamento, modalidades e evolução mensal       |

Filtros de ano, mensagens YoY, tooltips personalizados e insights dinâmicos complementam a análise. A página de pagamentos utiliza um insight HTML com destaque da modalidade líder.

## Resultados de referência

Valores obtidos durante a validação; não são resultados de uma nova execução do pipeline.

| Indicador                                           |        Resultado |
| --------------------------------------------------- | ---------------: |
| Valor dos produtos em pedidos entregues (sem frete) | R$ 13.221.498,11 |
| Itens vendidos em pedidos entregues                 |          110.197 |
| Pedidos entregues                                   |           96.478 |
| Ticket médio de produtos                            |        R$ 137,04 |
| Clientes únicos com pedidos entregues               |           93.358 |
| Clientes com 2+ pedidos entregues                   |            2.801 |
| Taxa de recompra                                    |            3,00% |
| Entregas válidas                                    |           96.470 |
| Entregas atrasadas                                  |            6.534 |
| Taxa de atraso                                      |            6,77% |
| Prazo médio de entrega                              |       12,56 dias |
| Registros de pagamento                              |          103.886 |
| Valor total de pagamentos (todos os status)         | R$ 16.008.872,12 |
| Pedidos com pagamento                               |           99.440 |
| Ticket médio de pagamento                           |        R$ 160,99 |
| Parcelamento médio de crédito                       |             3,51 |

São Paulo representa 38,33% do valor de produtos entregues; saúde e beleza lidera as categorias por valor. Cartão de crédito representa aproximadamente 78,34% do valor de pagamentos. A taxa de recompra refere-se à janela observada, não à retenção vitalícia.

## Como executar e atualizar

1. Obter os CSVs na fonte e colocar em `data/raw/` (ou caminho efetivamente configurado nos scripts).
2. Criar ambiente Python: `py -m venv .venv`; no PowerShell, `.\.venv\Scripts\Activate.ps1`. Instalar dependências do projeto; se não houver manifesto, verificar imports dos scripts (pandas e driver PostgreSQL, além de python-dotenv se utilizado). Não presumir versões não registradas.
3. Configurar PostgreSQL e criar o banco `ecommerce_intelligence`. Configurar `.env` local com as variáveis efetivamente lidas por `conexao_postgres.py` (consultar chamadas `os.getenv`). Nunca publicar credenciais.
4. Executar DDL na ordem das dependências: schemas, dimensões, fatos e views. Carregar dimensões antes das fatos dependentes. Scripts conhecidos: `etl_dim_produto.py`, `etl_fato_vendas.py`, `etl_fato_pagamentos.py`; executar também os ETLs de cliente, vendedor, tempo e pedidos conforme os nomes reais do projeto. Exemplo: `python python/etl_dim_produto.py` a partir da raiz, se esse for o caminho local.
5. Validar contagens, chaves, somas e integridade referencial antes de atualizar o relatório. Não executar cargas repetidas sem verificar a estratégia de truncamento/upsert dos scripts.
6. Atualizar as views no PostgreSQL se a lógica ou o esquema mudou. Abrir o PBIX, configurar a conexão PostgreSQL e selecionar Atualizar. Revisar erros de esquema e credenciais.
7. Conferir a dimensão `Dim Mes`, que deve cobrir os meses de vendas e pagamentos. Manter relacionamento ativo 1:\* por data mensal com pagamentos; revisar relações existentes de outras páginas, sem recriá-las indiscriminadamente.
8. Atualizar medidas DAX em `_Medidas` quando regras mudarem. Validar Todos, 2016, 2017 e 2018; testar tooltips, interações e ausência de dados.

## Limitações e interpretação

- 2016 é parcial (primeiro registro de vendas entregues em 15/09/2016); 2018 também é incompleto e contém meses residuais de pagamentos em setembro e outubro. Comparar meses disponíveis não garante cobertura diária equivalente.
- Vendas de produtos excluem frete e consideram entregues; pagamentos incluem frete e todos os status. Não são medidas equivalentes nem prova de receita reconhecida ou caixa liquidado.
- Datas de pagamentos no painel correspondem à compra do pedido, não à liquidação financeira.
- Parcelamento médio considera registros de crédito com parcelas positivas; ausência de registros elegíveis retorna branco.
- As análises são descritivas, não causais. Não há informação suficiente para inferir margem ou rentabilidade por modalidade.

## Documentação e publicação

Consultar [Memorando técnico e dicionário de métricas](docs/MEMORANDO_TECNICO.md).

Antes de publicar: finalizar design e limpeza técnica, revisar dependências, reconciliar os KPIs com o banco, conferir licença e atribuição da fonte, excluir `.env` e outros segredos do Git, rotacionar credenciais que tenham sido expostas e revisar imagens e arquivos PBIX quanto a informações pessoais. Não publicar CSVs ou arquivos grandes sem verificar licença e limites do GitHub. O projeto está funcionalmente construído; acabamento e auditoria final ainda são etapas locais.

Desenvolvido por **Brendon Oliveira**.  
[Conecte-se comigo no LinkedIn](https://www.linkedin.com/in/brendon-washington/)

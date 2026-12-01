# Memorando técnico — E-commerce Intelligence

## 1. Escopo e status

Dicionário das regras, indicadores e medidas recuperáveis do desenvolvimento das cinco páginas. A construção funcional foi concluída; limpeza, design e auditoria final permanecem sob responsabilidade do autor. O PBIX e os scripts finais não foram disponibilizados para inspeção nesta entrega. Assim, fórmulas marcadas **confirmada no desenvolvimento** reproduzem a lógica registrada nas conversas; fórmulas **referência** são especificações ou exemplos a confrontar com o modelo, não transcrições certificadas. Nomes visíveis em capturas não garantem a fórmula interna. Este documento não deve ser apresentado como inventário integral auditado do PBIX até a conferência indicada na seção final.

## 2. Modelo e regras transversais

| Entidade                      | Granularidade / regra                                      |
| ----------------------------- | ---------------------------------------------------------- |
| Dim produto                   | Um produto por `product_id`; 32.951 produtos               |
| Dim cliente                   | Registro de cliente; recorrência por `customer_unique_id`  |
| Dim vendedor                  | Vendedor identificado por sua chave                        |
| Dim tempo / calendário        | Contexto temporal; confirmar nomes e relações finais       |
| Fato vendas                   | Item de pedido; evitar contar linhas como pedidos          |
| `dw.fato_pedidos`             | Pedido; `order_id` único                                   |
| `dw.fato_pagamentos`          | Registro de pagamento; PK `(order_id,payment_sequential)`  |
| `analytics.vw_vendas_mensais` | Agregação mensal de vendas                                 |
| `analytics.vw_pagamentos`     | Pagamento enriquecido com pedido, data, modalidade e faixa |
| `Dim Mes`                     | Uma linha por mês existente nas fontes unificadas          |
| `_Medidas`                    | Organização das medidas DAX                                |

Não somar contagens distintas de clientes/pedidos entre categorias ou meses sem avaliar duplicidade. Não juntar itens e pagamentos diretamente por pedido para somar valores: uma relação muitos-para-muitos pode multiplicar montantes. Filtros de ano devem propagar-se pelas relações ativas; não assumir que todas as páginas utilizam a mesma dimensão sem verificar.

### Dimensão mensal e filtros

A dimensão foi ampliada por união distinta dos meses de vendas e pagamentos, corrigindo a omissão de setembro/outubro de 2018 (R$ 5.029,21). Colunas preservadas: `[Data Mes]`, `[Ano]`, `[Mes Numero]`, `[Mes Referencia]`. Relação ativa unidirecional 1:\* de `'Dim Mes'[Data Mes]` para `'analytics vw_pagamentos'[Data Mes]`.

**Confirmadas no desenvolvimento:**

```dax
Data Mes = DATE(YEAR('analytics vw_pagamentos'[data_compra]), MONTH('analytics vw_pagamentos'[data_compra]), 1)
Mês Ano = FORMAT('Dim Mes'[Data Mes], "mmm/yyyy", "pt-BR")
```

Ordenar `Mês Ano` por `Data Mes`. A fórmula completa da união de `Dim Mes` não foi recuperada; verificar no PBIX. `Dim Calendario`/`dim_calendario` foi discutida para filtro geral, mas sua implementação final precisa ser conferida.

## 3. Análise Executiva — catálogo de regras

As expressões abaixo são referências sem nomes físicos inventados. A origem é a fato ou view correspondente; identificar o nome exato no PBIX antes de reproduzir o DAX.

| Métrica                                                             | Fórmula lógica                      | Origem e filtro             | Interpretação / ressalva                                                                       |
| ------------------------------------------------------------------- | ----------------------------------- | --------------------------- | ---------------------------------------------------------------------------------------------- |
| Produtos Vendidos (`vendidos_dinamico`, Produtos Vendidos Dinâmico) | Contagem de itens                   | Vendas, entregues           | 110.197 itens; não produtos distintos                                                          |
| Ticket Médio                                                        | Soma de preço / pedidos distintos   | Vendas, entregues           | R$ 137,04; sem frete                                                                           |
| Clientes Únicos (`clientes_unicos_dinamico`)                        | DISTINCTCOUNT de customer_unique_id | Pedidos/clientes, entregues | 93.358; não somar meses                                                                        |
| Pedidos Entregues                                                   | DISTINCTCOUNT de order_id           | Pedidos, delivered          | 96.478; não exigir data de entrega para este KPI                                               |
| Taxa de Atraso Nacional                                             | Atrasadas / entregas válidas        | Pedidos, datas válidas      | 6,77%; denominador 96.470                                                                      |
| YoY de cada KPI                                                     | (atual − anterior) / anterior       | Contexto temporal           | Base anterior positiva; sem comparação quando não aplicável                                    |
| Mensagens e cores YoY                                               | Seta, percentual, texto e cor       | Medida YoY                  | Verde aumento, vermelho queda para indicadores comerciais; atraso requer interpretação inversa |

Para taxas, distinguir variação relativa (%) de diferença em pontos percentuais (p.p.). Não atribuir a uma medida existente uma fórmula de p.p. sem conferência. Os auxiliares de ano atual/anterior e acumulados devem ser exportados para verificar a implementação específica das quatro primeiras páginas.

## 4. Vendas e Produtos

| Métrica / visual                         | Fórmula lógica (referência)                 | Fonte / filtro                   | Interpretação                                                           |
| ---------------------------------------- | ------------------------------------------- | -------------------------------- | ----------------------------------------------------------------------- |
| Faturamento / valor de vendas            | SUM(price)                                  | Itens + pedidos entregues        | R$ 13.221.498,11; sem frete                                             |
| Evolução mensal                          | Valor de vendas agrupado pelo mês de compra | `analytics.vw_vendas_mensais`    | Tendência, sazonalidade e cobertura parcial                             |
| Top 10 categorias                        | Ranking por soma de preço                   | Produto + vendas entregues       | Categoria líder health_beauty: R$ 1.233.131,72                          |
| Top 10 produtos                          | Ranking por soma de preço                   | Produto + vendas entregues       | Produto identificado pela chave; não inferir nome comercial             |
| Participação por categoria               | Valor categoria / valor total no contexto   | Vendas                           | Remover somente filtro da categoria no denominador conforme regra final |
| Melhor produto / categoria / código      | Primeiro colocado no ranking                | Vendas + produto                 | Confirmar critério de desempate e filtros                               |
| Quantidade e participação melhor produto | Itens do líder; valor líder / total         | Vendas                           | Não confundir participação monetária e volume                           |
| Produtos cadastrados                     | Contagem distinta de product_id             | Dim produto                      | 32.951 cadastrados; não vendidos                                        |
| Tooltip mensal e top produtos            | Medidas de vendas sob contexto do mês       | View mensal e detalhe de produto | Top N deve respeitar mês; confirmar N e ranking no PBIX                 |

Nomes observados a reconciliar: `Faturamento Mensal Tooltip`, `Faturamento Produto Tooltip`, `Faturamento Categorias`, `Faturamento Rosca`, `Faturamento Top 5 Rosca`, `Itens por Categoria Tooltip`, `Melhor Produto Categoria`, `Melhor Produto Código`, `Melhor Produto Participação`, `Melhor Produto Unidades`, `Participação Melhor Produto`, `Quantidade Melhor Produto`, `ID Completo Produto Tooltip`. Fórmulas internas não recuperadas. Produtos sem categoria e sem tradução não devem ser eliminados silenciosamente: no ETL de produto foram identificados 610 sem categoria e 623 sem tradução; na análise de itens entregues, 1.537 e 1.559 registros respectivamente.

## 5. Clientes e Comportamentos

| Métrica                                  | Fórmula lógica (referência)                        | Origem / filtro             | Interpretação                                                              |
| ---------------------------------------- | -------------------------------------------------- | --------------------------- | -------------------------------------------------------------------------- |
| Clientes Únicos                          | DISTINCTCOUNT(customer_unique_id)                  | Pedidos entregues + cliente | 93.358                                                                     |
| Clientes com 2+ Pedidos                  | Contar clientes com pelo menos 2 pedidos distintos | Mesmo contexto              | 2.801                                                                      |
| Taxa de Recompra                         | Clientes 2+ / clientes únicos                      | Mesmo contexto              | 3,00%; janela observada                                                    |
| Pedidos por Cliente (Média)              | Pedidos distintos / clientes únicos                | Mesmo contexto              | Frequência média                                                           |
| Frequência de Compra por Cliente         | Contagem distinta de pedidos por cliente           | Mesmo contexto              | Máximo observado 15                                                        |
| Distribuição por Quantidade de Pedidos   | Contagem de clientes por frequência                | Mesmo contexto              | 90.557 com um pedido; 2.573 com dois                                       |
| Participação Clientes Estado             | Clientes do estado / total                         | Cliente + pedidos           | Confirmar remoção de filtros e tratamento de clientes em múltiplos estados |
| Taxa Recompra Mensal / YoY / Variação PP | Recompra no mês; comparação relativa ou p.p.       | Contexto temporal           | Recompra dentro da janela não equivale a coorte de retenção                |
| Insight Perfil Clientes HTML             | Mensagem dinâmica sobre perfil                     | Medidas auxiliares          | Conferir texto e CSS finais                                                |

Outros nomes observados: `Pedidos por Cliente Média`, `Pedidos por Cliente Ano Anterior`, `Pedidos por Cliente YoY`, `Pedidos por Cliente YoY Texto`, `Taxa Recompra Ano Anterior`, `Taxa Recompra YoY Cor`, `Taxa Recompra YoY Texto`, `Insight Perfil Clientes`. Fórmulas exatas pendentes de exportação. Escala de frequência deve ser linear, não logarítmica.

## 6. Logística e Entregas

| Métrica                          | Fórmula lógica (referência)                | Origem / filtro      | Resultado / interpretação                         |
| -------------------------------- | ------------------------------------------ | -------------------- | ------------------------------------------------- |
| Entregas Válidas                 | Contar pedidos entregues com datas válidas | Fato pedidos         | 96.470                                            |
| Entregas Atrasadas               | Entrega real posterior à estimada          | Entregas válidas     | 6.534                                             |
| Entregas no Prazo                | Válidas − atrasadas                        | Entregas válidas     | 89.936                                            |
| Taxa de Atraso                   | Atrasadas / válidas                        | Entregas válidas     | 6,77%                                             |
| Percentual Entregas no Prazo     | No prazo / válidas                         | Entregas válidas     | 93,23%                                            |
| Prazo Médio de Entrega           | Média do intervalo compra → entrega        | Entregas válidas     | 12,56 dias; confirmar precisão de dias no DAX/SQL |
| Evolução da Taxa de Atraso       | Taxa por mês                               | Pedidos válidos      | Comparar denominadores mensais                    |
| Taxa de Atraso por Estado        | Atrasadas / válidas no estado              | Estado do cliente    | AL 21,41%; RR tem apenas 41 entregas válidas      |
| Entregas por Status              | Contagem distinta por status               | Todos os pedidos     | Não limitar a delivered neste visual              |
| Taxa Atraso Máxima/Mínima Estado | Extremos das taxas estaduais               | Estados elegíveis    | Verificar volume mínimo e empate                  |
| Variação de taxa (p.p.)          | 100 × (taxa atual − anterior)              | Períodos comparáveis | Queda de atraso é favorável                       |
| Tooltip logístico                | Prazo, volume e taxa no contexto           | Mês/estado           | Não confundir taxa estadual com nacional          |

Nomes observados: `Entregas Válidas Ano Anterior`, `Entregas Válidas YoY`, `Entregas Atrasadas YoY`, `Entregas no Prazo YoY`, `Entregas por Pontualidade`, `Prazo Médio de Entrega Ano Anterior`, `Prazo Médio Tooltip Estado`, `Taxa de Atraso Nacional Dinâmica`, `Taxa de Atraso Ano Anterior`, `Taxa de Atraso Variação p.p.`, `Taxa de Atraso Variação Texto`, `Mensagem Atraso Dinâmica`, `Legenda Taxa Atraso Máxima`, `Legenda Taxa Atraso Mínima`. As fórmulas e cores específicas devem ser conferidas no modelo. Oito pedidos entregues sem data de entrega foram identificados; não entram na taxa de atraso validada.

## 7. Análise de Pagamentos — fórmulas confirmadas no desenvolvimento

Fonte: `analytics.vw_pagamentos`, importada como `'analytics vw_pagamentos'`. A view junta `dw.fato_pagamentos` com `dw.fato_pedidos` por `order_id`; campos adicionais incluem `pedido_sk`, `order_status`, `data_compra`, `mes_referencia`, `ano_compra`, `forma_pagamento` e `faixa_parcelamento`. Modalidades: Cartão de Crédito, Cartão de Débito, Boleto, Voucher, Não Definido. Faixas: Não Informado, 1 Parcela, 2 a 3 Parcelas, 4 a 6 Parcelas, 7 a 10 Parcelas, Mais de 10 Parcelas.

103.886 registros, 99.440 pedidos distintos, 2.961 pedidos com múltiplos registros, um pedido sem pagamento. Dois registros de crédito com zero parcelas e nove registros com valor zero. Não há filtro de status nos KPIs de pagamentos. Valores não representam necessariamente receita realizada.

### Valor Total Pagamentos

Soma monetária; inclui frete e todos os status; R$ 16.008.872,12. Respeita o contexto temporal e demais filtros compatíveis.

```dax
Valor Total Pagamentos = SUM('analytics vw_pagamentos'[payment_value])
```

### Pedidos com Pagamento

Pedidos com registro de pagamento, inclusive registros de valor zero; 99.440. Respeita o contexto temporal e demais filtros compatíveis.

```dax
Pedidos com Pagamento = DISTINCTCOUNT('analytics vw_pagamentos'[order_id])
```

### Ticket Médio Pagamento

Valor por pedido com pagamento; R$ 160,99; alternativa zero quando denominador não é válido. Respeita o contexto temporal e demais filtros compatíveis.

```dax
Ticket Médio Pagamento = DIVIDE([Valor Total Pagamentos], [Pedidos com Pagamento], 0)
```

### Parcelamento Médio

Média por registro de crédito elegível, não por pedido nem ponderada por valor; 3,51; branco sem registros elegíveis. Respeita o contexto temporal e demais filtros compatíveis.

```dax
Parcelamento Médio = CALCULATE(AVERAGE('analytics vw_pagamentos'[payment_installments]), 'analytics vw_pagamentos'[payment_type] = "credit_card", 'analytics vw_pagamentos'[payment_installments] > 0)
```

### Participação Modalidade Pagamento

Numerador: valor da modalidade no contexto. Denominador: valor total removendo filtros de modalidade e tipo; mantém o mês/ano e outros filtros. Não mede quantidade de transações.

```dax
Participação Modalidade Pagamento =
DIVIDE([Valor Total Pagamentos],
    CALCULATE([Valor Total Pagamentos],
        REMOVEFILTERS('analytics vw_pagamentos'[forma_pagamento],
                      'analytics vw_pagamentos'[payment_type])), 0)
```

### Comparações anuais de pagamentos

As cinco medidas abaixo são reproduzidas para cada KPI, com nomes completos. O valor principal continua representando todo o período selecionado; somente a variação usa meses comparáveis. `Ano Anterior` aplica os meses atuais ao ano anterior; `Atual Comparável` usa a interseção dos meses disponíveis na dimensão. Sem ano único ou base anterior positiva, não há comparação. A disponibilidade na dimensão não garante registros elegíveis para cada métrica nem cobertura diária igual. 2017 vs. 2016 é especialmente distorcido pela base parcial; 2018 tem meses residuais. Não interpretar crescimento como comparação entre anos completos.

#### Valor Total Pagamentos — auxiliares, YoY, texto e cor

```dax
Valor Total Pagamentos Ano Anterior =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
RETURN IF(NOT ISBLANK(AnoSelecionado),
    CALCULATE([Valor Total Pagamentos], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado - 1,
        TREATAS(MesesAtuais, 'Dim Mes'[Mes Numero])))

Valor Total Pagamentos Atual Comparável =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
VAR MesesAnoAnterior = CALCULATETABLE(VALUES('Dim Mes'[Mes Numero]),
    REMOVEFILTERS('Dim Mes'), 'Dim Mes'[Ano] = AnoSelecionado - 1)
VAR MesesComparaveis = INTERSECT(MesesAtuais, MesesAnoAnterior)
RETURN IF(NOT ISBLANK(AnoSelecionado) && COUNTROWS(MesesComparaveis) > 0,
    CALCULATE([Valor Total Pagamentos], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado,
        TREATAS(MesesComparaveis, 'Dim Mes'[Mes Numero])))

Valor Total Pagamentos YoY =
VAR ValorAtual = [Valor Total Pagamentos Atual Comparável]
VAR ValorAnterior = [Valor Total Pagamentos Ano Anterior]
RETURN IF(NOT ISBLANK(ValorAtual) && NOT ISBLANK(ValorAnterior) && ValorAnterior > 0,
    DIVIDE(ValorAtual - ValorAnterior, ValorAnterior), BLANK())

Valor Total Pagamentos YoY Texto =
VAR Variacao = [Valor Total Pagamentos YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "Sem comparação anual",
    Variacao > 0, "▲ " & FORMAT(Variacao, "0.00%") & " vs. ano anterior",
    Variacao < 0, "▼ " & FORMAT(ABS(Variacao), "0.00%") & " vs. ano anterior",
    "▬ 0,00% vs. ano anterior")

Valor Total Pagamentos YoY Cor =
VAR Variacao = [Valor Total Pagamentos YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "#9CA3AF",
    Variacao > 0, "#00C853", Variacao < 0, "#FF5252", "#9CA3AF")
```

#### Pedidos com Pagamento — auxiliares, YoY, texto e cor

```dax
Pedidos com Pagamento Ano Anterior =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
RETURN IF(NOT ISBLANK(AnoSelecionado),
    CALCULATE([Pedidos com Pagamento], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado - 1,
        TREATAS(MesesAtuais, 'Dim Mes'[Mes Numero])))

Pedidos com Pagamento Atual Comparável =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
VAR MesesAnoAnterior = CALCULATETABLE(VALUES('Dim Mes'[Mes Numero]),
    REMOVEFILTERS('Dim Mes'), 'Dim Mes'[Ano] = AnoSelecionado - 1)
VAR MesesComparaveis = INTERSECT(MesesAtuais, MesesAnoAnterior)
RETURN IF(NOT ISBLANK(AnoSelecionado) && COUNTROWS(MesesComparaveis) > 0,
    CALCULATE([Pedidos com Pagamento], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado,
        TREATAS(MesesComparaveis, 'Dim Mes'[Mes Numero])))

Pedidos com Pagamento YoY =
VAR ValorAtual = [Pedidos com Pagamento Atual Comparável]
VAR ValorAnterior = [Pedidos com Pagamento Ano Anterior]
RETURN IF(NOT ISBLANK(ValorAtual) && NOT ISBLANK(ValorAnterior) && ValorAnterior > 0,
    DIVIDE(ValorAtual - ValorAnterior, ValorAnterior), BLANK())

Pedidos com Pagamento YoY Texto =
VAR Variacao = [Pedidos com Pagamento YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "Sem comparação anual",
    Variacao > 0, "▲ " & FORMAT(Variacao, "0.00%") & " vs. ano anterior",
    Variacao < 0, "▼ " & FORMAT(ABS(Variacao), "0.00%") & " vs. ano anterior",
    "▬ 0,00% vs. ano anterior")

Pedidos com Pagamento YoY Cor =
VAR Variacao = [Pedidos com Pagamento YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "#9CA3AF",
    Variacao > 0, "#00C853", Variacao < 0, "#FF5252", "#9CA3AF")
```

#### Ticket Médio Pagamento — auxiliares, YoY, texto e cor

```dax
Ticket Médio Pagamento Ano Anterior =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
RETURN IF(NOT ISBLANK(AnoSelecionado),
    CALCULATE([Ticket Médio Pagamento], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado - 1,
        TREATAS(MesesAtuais, 'Dim Mes'[Mes Numero])))

Ticket Médio Pagamento Atual Comparável =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
VAR MesesAnoAnterior = CALCULATETABLE(VALUES('Dim Mes'[Mes Numero]),
    REMOVEFILTERS('Dim Mes'), 'Dim Mes'[Ano] = AnoSelecionado - 1)
VAR MesesComparaveis = INTERSECT(MesesAtuais, MesesAnoAnterior)
RETURN IF(NOT ISBLANK(AnoSelecionado) && COUNTROWS(MesesComparaveis) > 0,
    CALCULATE([Ticket Médio Pagamento], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado,
        TREATAS(MesesComparaveis, 'Dim Mes'[Mes Numero])))

Ticket Médio Pagamento YoY =
VAR ValorAtual = [Ticket Médio Pagamento Atual Comparável]
VAR ValorAnterior = [Ticket Médio Pagamento Ano Anterior]
RETURN IF(NOT ISBLANK(ValorAtual) && NOT ISBLANK(ValorAnterior) && ValorAnterior > 0,
    DIVIDE(ValorAtual - ValorAnterior, ValorAnterior), BLANK())

Ticket Médio Pagamento YoY Texto =
VAR Variacao = [Ticket Médio Pagamento YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "Sem comparação anual",
    Variacao > 0, "▲ " & FORMAT(Variacao, "0.00%") & " vs. ano anterior",
    Variacao < 0, "▼ " & FORMAT(ABS(Variacao), "0.00%") & " vs. ano anterior",
    "▬ 0,00% vs. ano anterior")

Ticket Médio Pagamento YoY Cor =
VAR Variacao = [Ticket Médio Pagamento YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "#9CA3AF",
    Variacao > 0, "#00C853", Variacao < 0, "#FF5252", "#9CA3AF")
```

#### Parcelamento Médio — auxiliares, YoY, texto e cor

```dax
Parcelamento Médio Ano Anterior =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
RETURN IF(NOT ISBLANK(AnoSelecionado),
    CALCULATE([Parcelamento Médio], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado - 1,
        TREATAS(MesesAtuais, 'Dim Mes'[Mes Numero])))

Parcelamento Médio Atual Comparável =
VAR AnoSelecionado = SELECTEDVALUE('Dim Mes'[Ano])
VAR MesesAtuais = VALUES('Dim Mes'[Mes Numero])
VAR MesesAnoAnterior = CALCULATETABLE(VALUES('Dim Mes'[Mes Numero]),
    REMOVEFILTERS('Dim Mes'), 'Dim Mes'[Ano] = AnoSelecionado - 1)
VAR MesesComparaveis = INTERSECT(MesesAtuais, MesesAnoAnterior)
RETURN IF(NOT ISBLANK(AnoSelecionado) && COUNTROWS(MesesComparaveis) > 0,
    CALCULATE([Parcelamento Médio], REMOVEFILTERS('Dim Mes'),
        'Dim Mes'[Ano] = AnoSelecionado,
        TREATAS(MesesComparaveis, 'Dim Mes'[Mes Numero])))

Parcelamento Médio YoY =
VAR ValorAtual = [Parcelamento Médio Atual Comparável]
VAR ValorAnterior = [Parcelamento Médio Ano Anterior]
RETURN IF(NOT ISBLANK(ValorAtual) && NOT ISBLANK(ValorAnterior) && ValorAnterior > 0,
    DIVIDE(ValorAtual - ValorAnterior, ValorAnterior), BLANK())

Parcelamento Médio YoY Texto =
VAR Variacao = [Parcelamento Médio YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "Sem comparação anual",
    Variacao > 0, "▲ " & FORMAT(Variacao, "0.00%") & " vs. ano anterior",
    Variacao < 0, "▼ " & FORMAT(ABS(Variacao), "0.00%") & " vs. ano anterior",
    "▬ 0,00% vs. ano anterior")

Parcelamento Médio YoY Cor =
VAR Variacao = [Parcelamento Médio YoY]
RETURN SWITCH(TRUE(), ISBLANK(Variacao), "#9CA3AF",
    Variacao > 0, "#60A5FA", Variacao < 0, "#FBBF24", "#9CA3AF")
```

### Decisão visual: Parcelamento Médio

Azul `#60A5FA` indica aumento; amarelo `#FBBF24` indica redução; cinza `#9CA3AF` indica estabilidade ou ausência de comparação. A escolha evita associar automaticamente aumento a melhora ou redução a piora: parcelamento é comportamento de pagamento, não medida de rentabilidade. As setas indicam direção, sem julgamento. Nos demais KPIs de pagamento, verde `#00C853` e vermelho `#FF5252` sinalizam crescimento e queda, não comprovam lucro.

### Tooltip de pagamentos

```dax
Título Tooltip Pagamentos =
VAR DataSelecionada = SELECTEDVALUE('Dim Mes'[Data Mes])
RETURN IF(NOT ISBLANK(DataSelecionada),
    "Pagamentos | " & FORMAT(DataSelecionada, "mmmm/yyyy", "pt-BR"),
    "Resumo Mensal de Pagamentos")
```

Página oculta de 480 × 340 px, vinculada ao gráfico mensal; quatro medidas base e barras de participação por modalidade. Sem YoY para preservar clareza. Valores observados:

| Mês      | Valor (arredondado) | Pedidos |    Ticket | Parcelas |
| -------- | ------------------: | ------: | --------: | -------: |
| Out/2016 |        R$ 59,09 mil |     324 | R$ 182,38 |     4,41 |
| Nov/2017 |          R$ 1,19 mi |   7.544 | R$ 158,39 |     3,69 |
| Ago/2018 |          R$ 1,02 mi |   6.512 | R$ 157,01 |     3,33 |
| Set/2018 |         R$ 4,44 mil |      16 | R$ 277,47 |   Branco |

Setembro/2018: 100% do valor em vouchers, sem crédito elegível. Branco não deve ser convertido em zero. Percentuais arredondados podem somar 100,01%.

### Insight dinâmico

```dax
Modalidade Pagamento Predominante =
VAR Modalidades = ADDCOLUMNS(VALUES('analytics vw_pagamentos'[forma_pagamento]),
    "@ValorPago", [Valor Total Pagamentos])
VAR ModalidadeLider = TOPN(1, FILTER(Modalidades, [@ValorPago] > 0),
    [@ValorPago], DESC, 'analytics vw_pagamentos'[forma_pagamento], ASC)
RETURN MAXX(ModalidadeLider, 'analytics vw_pagamentos'[forma_pagamento])

Participação Modalidade Predominante =
VAR ModalidadeLider = [Modalidade Pagamento Predominante]
RETURN IF(NOT ISBLANK(ModalidadeLider),
    CALCULATE([Participação Modalidade Pagamento],
        'analytics vw_pagamentos'[forma_pagamento] = ModalidadeLider), BLANK())

Insight Dinâmico Pagamentos HTML =
VAR ModalidadeLider = [Modalidade Pagamento Predominante]
VAR Participacao = [Participação Modalidade Predominante]
VAR Mensagem = IF(NOT ISBLANK(ModalidadeLider) && NOT ISBLANK(Participacao),
    "A modalidade predominante é <span style='color:#FBBF24;font-weight:600;'>"
    & ModalidadeLider & "</span>, representando <span style='color:#328BEE;font-weight:700;'>"
    & FORMAT(Participacao, "0.00%") & "</span> do valor total dos pagamentos no período selecionado.",
    "<span style='color:#94A3B8;'>Não há dados de pagamentos para o período selecionado.</span>")
RETURN "<div style='font-family:Segoe UI, Arial, sans-serif;background-color:#101D31;border:1px solid #334155;border-radius:8px;padding:12px 16px;box-sizing:border-box;width:100%;'>"
    & "<div style='color:#FBBF24;font-size:14px;font-weight:600;margin-bottom:6px;'>Insight de Pagamentos</div>"
    & "<div style='color:#FFFFFF;font-size:13px;line-height:1.6;'>" & Mensagem & "</div></div>"
```

CSS equivalente ao registrado, com espaços compactados. Visual HTML Content Secure. Ranking monetário com desempate alfabético, somente modalidades com valor positivo. Participação do líder calculada sobre todas as modalidades no contexto temporal. Cartão de crédito liderou Todos (78,34%), 2016 (81,81%), 2017 (77,76%) e 2018 (78,81%), aproximadamente. Não significa maior rentabilidade. A versão de texto simples, se mantida, usa as mesmas duas auxiliares sem HTML; verificar se foi excluída.

### Gráficos de pagamentos

| Visual                   | Campos / regra                                                                    |
| ------------------------ | --------------------------------------------------------------------------------- |
| Evolução mensal          | `Dim Mes[Mês Ano]` e `[Valor Total Pagamentos]`                                   |
| Valor por modalidade     | `forma_pagamento` e `[Valor Total Pagamentos]`; tooltip pedidos distintos         |
| Distribuição de parcelas | Contagem de `payment_sequential` por faixa; crédito apenas, excluir Não Informado |
| Rosca                    | Valor por modalidade; participação monetária e pedidos no tooltip                 |

## 8. Formatação e apresentação

Monetários compactos: até 999,9 mil usar mil; a partir de 1 milhão usar mi (evitar 1.000 mil). Exibir ticket em moeda com duas casas; contagens inteiras; taxas em porcentagem com duas casas; prazo/parcelamento com duas casas. Formato dinâmico não deve transformar valores de eixo numérico em texto. A padronização visual definitiva ainda será feita pelo autor. HTML de pagamentos usa fundo `#101D31`, borda `#334155`, texto `#FFFFFF`, destaque `#FBBF24` e `#328BEE`, ausência `#94A3B8`.

## 9. Auditoria e atualização

Referências anuais de pagamentos: 2016 R$ 59.362,34; 2017 R$ 7.249.746,73; 2018 R$ 8.699.763,05. Somam R$ 16.008.872,12. Pedidos: 328, 45.101 e 54.011. Comparação de pedidos em 2017: 14.589 vs 328; em 2018: 54.011 vs 31.884. Conferir os percentuais diretamente com precisão integral. Parcelamento comparável: 2017 3,59 vs 4,36; 2018 3,30 vs 3,81 (arredondados). Todos/2016 sem comparação.

Consulta de conferência sugerida (campos conhecidos da view):

```sql
SELECT ano_compra, COUNT(*) AS registros,
       COUNT(DISTINCT order_id) AS pedidos,
       SUM(payment_value) AS valor,
       SUM(payment_value) / NULLIF(COUNT(DISTINCT order_id), 0) AS ticket,
       AVG(payment_installments) FILTER (
           WHERE payment_type = 'credit_card' AND payment_installments > 0
       ) AS parcelas
FROM analytics.vw_pagamentos
GROUP BY ano_compra ORDER BY ano_compra;
```

Reconciliar vendas por item, clientes por identificador único, logística por pedido e pagamentos por registro. Testar filtro de ano em todas as páginas, totais e meses residuais, tooltips, ranking, ausência de dados, cores e relações. Não excluir `Data Mes` ou `Mês Ano` na limpeza. Diagnósticos temporários identificados: `Teste Valor Pagamentos`, `Teste Pagamentos Sem Dim Mes`, `Teste Pagamentos Sem Filtro`, `Teste Pagamentos Ano Fato`, `Pagamentos Sem Correspondencia`, `Status Correspondencia Mes`, `Diagnostico Pagamentos Sem Mes`; excluir somente após confirmar dependências.

## 10. Fechamento do inventário DAX

Para completar a documentação com cada fórmula efetivamente presente, exportar o modelo final após a limpeza. No Power BI Desktop, na Exibição de consulta DAX (se disponível na versão), executar:

```dax
EVALUATE INFO.VIEW.MEASURES()
```

Exportar/copiar os resultados incluindo nome, tabela, expressão, formato e descrição. Se indisponível, usar a exibição de modelo ou exportação TMDL/PBIP, sem credenciais. Também conferir `INFO.VIEW.RELATIONSHIPS()` e `INFO.VIEW.COLUMNS()` quando disponíveis. Revisar medidas ocultas, auxiliares, colunas calculadas, filtros de visual/página e dependências de HTML/tooltips. Acrescentar as expressões exatas das páginas 1–4, fórmulas da dimensão temporal e medidas adicionais não recuperadas. O catálogo deste memorando cobre os indicadores conhecidos, mas não substitui essa extração. Registrar versão/data do PBIX auditado e atualizar este documento após mudanças.

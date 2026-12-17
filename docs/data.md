# Modelo e convenções
Cada registro corresponde a um item, com preço unitário e quantidade. Valores inteiros em centavos evitam desvios na soma. Datas e horas representam horário comercial local.

~~~mermaid
erDiagram
 dim_date ||--o{ fact_item : day
 dim_store ||--o{ fact_item : store_id
 dim_product ||--o{ fact_item : product_id
~~~

|Campos|Definição|
|---|---|
|item_id, sale_id, customer_id|Chaves de item, pedido e cliente fictício. Zero indica cliente desconhecido.|
|sold_at, day, hour, month_key|Horário, dia, hora cheia e mês ISO|
|store_id, store|Chave interna e nome da unidade|
|product_id, product, category, size_ml|Variante, produto, família e volume em mililitros|
|unit_price, unit_cost, quantity|Preço de tabela, custo por unidade e quantidade|
|gross, discount, total, cost|Preço vezes quantidade, desconto do item, bruto menos desconto e custo estendido|
|payment, channel, status|Meio de pagamento, canal e situação do pedido|

O resultado bruto após CMV exclui cancelamentos e despesas fixas. O ticket divide receita por pedidos distintos. A taxa de cancelamento usa pedidos cancelados sobre todos os pedidos visíveis. As classes A e B incluem o produto que ultrapassa 80% e 95% respectivamente. O crescimento divide a diferença pela receita do período anterior. Meses sem base aparecem sem comparação.

A promoção de quarta-feira reduz o valor em 10%. Os feriados representam quatro datas fixas. A seed 42 controla pedidos e preços. Duplicatas iguais são descartadas, conflitos interrompem a carga e a transação protege o snapshot anterior. As chaves dimensionais são internas a cada carga.

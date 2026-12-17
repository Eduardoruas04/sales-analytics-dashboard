# Reprodução no Power BI Desktop
Execute a carga, exponha PostgreSQL apenas em localhost se precisar acessar o Compose pelo host e crie parâmetros de texto Server (host:porta) e DatabaseName. Use as credenciais pelo diálogo do conector. Cole cada .pq em uma consulta em branco com o nome do arquivo sem extensão. Marque dim_date como tabela de datas por day. Ligue cada dimensão à fact_item em 1 para muitos, direção única, pelas chaves store_id, product_id e day. Oculte IDs e colunas monetárias em centavos. Crie uma medida por linha de measures.dax com separadores internacionais. Formate dinheiro em reais e razões como percentual.

Sincronize filtros day, store, product, category, channel e payment. Páginas sugeridas

1. Executiva com cartões Receita, Pedidos, Ticket, Cancelamento e linhas Receita e Meta por month_key.
2. Vendas com barras por channel e payment.
3. Produtos com matriz product, Ranking, ABC e Receita. Empates compartilham classe.
4. Financeira com Bruta, CMV, Lucro e Margem por mês.
5. Temporal com Pedidos por hour e Mensal e Anual por mês.
6. Unidades com Receita, Lucro e Pedidos por store.

Conferir Receita de R$ 3.416.678,80 sem filtros. A meta mensal é ilustrativa. Desktop indisponível no Linux desta entrega. M e DAX ainda exigem validação, sem PBIX/PBIP.

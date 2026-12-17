CREATE TABLE IF NOT EXISTS dim_store(store_id integer primary key, store text unique not null);
CREATE TABLE IF NOT EXISTS dim_product(product_id integer primary key, product text, category text, size_ml integer, unique(product,category,size_ml));
CREATE TABLE IF NOT EXISTS dim_date(day date primary key, month_key text not null);
CREATE TABLE IF NOT EXISTS fact_item(
 item_id integer primary key, sale_id integer not null, sold_at timestamp not null,
 store_id integer references dim_store, product_id integer references dim_product,
 day date references dim_date, hour integer, customer_id integer,
 payment text, channel text, status text, quantity integer check(quantity>0),
 unit_price integer, unit_cost integer, discount integer, gross integer, cost integer,
 total integer check(total=gross-discount));
CREATE INDEX IF NOT EXISTS ix_sales ON fact_item(store_id,day);
CREATE INDEX IF NOT EXISTS ix_order ON fact_item(sale_id);
DROP VIEW IF EXISTS monthly;
DROP VIEW IF EXISTS sales;
CREATE VIEW sales AS
 SELECT f.*,s.store,p.product,p.category,p.size_ml,d.month_key
 FROM fact_item f JOIN dim_store s USING(store_id)
 JOIN dim_product p USING(product_id) JOIN dim_date d USING(day);
CREATE VIEW monthly AS
 WITH amounts AS (
 SELECT month_key,sum(total) AS revenue FROM sales WHERE status='Concluída' GROUP BY month_key)
 SELECT *,lag(revenue) OVER(ORDER BY month_key) AS previous,
 revenue-(SELECT avg(revenue) FROM amounts) AS deviation FROM amounts;

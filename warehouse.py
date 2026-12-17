"""Reconstrução transacional das tabelas a partir do CSV completo."""
import logging
import os
from pathlib import Path
from typing import Callable, Iterable

from sales import export, extract


def statements(rows: Iterable[dict]) -> Iterable[tuple]:
    stores: dict = {}
    products: dict = {}
    dates = set()
    for source in rows:
        row = source.copy()
        store = row.pop("store")
        product = tuple(row.pop(k) for k in ("product", "category", "size_ml"))
        day = row["day"]
        if store not in stores:
            stores[store] = len(stores) + 1
            yield "dim_store", dict(store_id=stores[store], store=store)
        if product not in products:
            products[product] = len(products) + 1
            yield "dim_product", dict(product_id=products[product], product=product[0],
                                      category=product[1], size_ml=product[2])
        if day not in dates:
            dates.add(day)
            yield "dim_date", dict(day=day, month_key=day[:7])
        yield "fact_item", dict(row, store_id=stores[store], product_id=products[product])


def insert_sql(table: str, row: dict) -> str:
    """Colunas originadas exclusivamente pelo gerador interno."""
    return f"INSERT INTO {table} ({','.join(row)}) VALUES ({','.join(':'+k for k in row)})"


def replace_snapshot(execute: Callable, rows: Iterable[dict]) -> None:
    """Exige transação externa e suporte a execução em lote."""
    for query in Path("sql/schema.sql").read_text().split(";"):
        if query.strip():
            execute(query, {})
    for table in ("fact_item", "dim_store", "dim_product", "dim_date"):
        execute(f"DELETE FROM {table}", {})
    batch: list = []
    for table, row in statements(rows):
        if table != "fact_item":
            execute(insert_sql(table, row), row)
            continue
        batch.append(row)
        if len(batch) == 2000:
            execute(insert_sql(table, row), batch)
            batch.clear()
    if batch:
        execute(insert_sql("fact_item", batch[0]), batch)


def load(url: str) -> None:
    from sqlalchemy import create_engine, text

    engine = create_engine(url)
    with engine.begin() as connection:
        replace_snapshot(lambda sql, params: connection.execute(text(sql), params), extract())
        logging.info("event=loaded rows=%s", connection.scalar(text("SELECT count(*) FROM sales")))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        export()
        load(os.environ["DATABASE_URL"])
    except Exception as error:
        logging.error("event=etl_failed type=%s", type(error).__name__)
        raise SystemExit(1)

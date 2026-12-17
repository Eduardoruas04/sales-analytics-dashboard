"""Geração sintética e validação de um snapshot de itens."""
import csv
import logging
from datetime import datetime, timedelta
from pathlib import Path
from random import Random
from typing import Iterator

CATALOG = [
    ("Chocolate", "Shake", 16), ("Morango", "Shake", 17),
    ("Paçoca", "Shake", 18), ("Manga", "Suco", 10),
    ("Limão", "Suco", 9), ("Mocha", "Café", 14),
]
STORES = ["Centro", "Shopping", "Parque"]
START = datetime(2024, 1, 1)
PATH = Path("data/items.csv")


def generate(seed: int = 42) -> Iterator[dict]:
    """Sorteia pedidos completos, com preços em centavos."""
    rng = Random(seed)
    item = sale = 0
    for day in range(731):
        date = START + timedelta(days=day)
        holiday = date.strftime("%m-%d") in {"01-01", "04-21", "09-07", "12-25"}
        demand = (1.4 if date.weekday() >= 5 else 1) * (1.3 if holiday else 1)
        demand *= 1.22 if date.month in (1, 2, 9, 10, 12) else 1
        for _ in range(int(rng.randint(86, 120) * demand)):
            sale += 1
            hour = rng.choices(range(10, 22), [1, 2, 5, 6, 4, 5, 7, 8, 7, 9, 8, 3])[0]
            stamp = date.replace(hour=hour, minute=rng.randrange(60))
            store = rng.choices(STORES, [4, 5, 3])[0]
            order = dict(sale_id=sale, sold_at=stamp.isoformat(), store=store,
                         payment=rng.choices(["Pix", "Cartão", "Dinheiro"], [5, 4, 1])[0],
                         channel=rng.choices(["Balcão", "Entrega"], [7, 3])[0],
                         status="Cancelada" if rng.random() < .035 else "Concluída",
                         customer_id=rng.randint(1, 25000))
            for _ in range(rng.choices([1, 2, 3], [5, 4, 1])[0]):
                item += 1
                name, category, base = rng.choices(CATALOG, [8, 6, 4, 3, 2, 3])[0]
                size = rng.choice([300, 500])
                price = base * 100 + (size - 300) * 2 + 100 * (store == "Shopping")
                price += 100 * (date.year - 2024)
                quantity = rng.choices([1, 2, 3], [8, 2, 1])[0]
                discount = price * quantity // 10 if date.weekday() == 2 else 0
                yield dict(order, item_id=item, product=name, category=category,
                           size_ml=size, quantity=quantity, unit_price=price,
                           unit_cost=int(price * rng.uniform(.29, .48)), discount=discount,
                           total=price * quantity - discount)


def export(path: Path = PATH) -> None:
    path.parent.mkdir(exist_ok=True)
    with path.with_suffix(".tmp").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(next(generate())))
        writer.writeheader()
        writer.writerows(generate())
    path.with_suffix(".tmp").replace(path)


def extract(path: Path = PATH) -> Iterator[dict]:
    """Descarta duplicatas exatas e rejeita snapshots inconsistentes."""
    seen: dict = {}
    orders: dict = {}
    with path.open() as stream:
        reader = csv.DictReader(stream)
        expected = set(next(generate()))
        fields = reader.fieldnames or []
        if len(fields) != len(expected) or set(fields) != expected:
            raise ValueError("Cabeçalho incompatível com a origem de vendas")
        for raw in reader:
            if None in raw:
                raise ValueError("Linha com colunas excedentes")
            row: dict = {key: (value or "").strip() for key, value in raw.items()}
            row["customer_id"] = row.get("customer_id") or "0"
            for key in "sale_id item_id customer_id size_ml quantity unit_price unit_cost discount total".split():
                row[key] = int(row[key])
            item = row["item_id"]
            if item in seen:
                if row != seen[item]:
                    raise ValueError(f"Item conflitante {item}")
                logging.warning("event=duplicate item=%d", item)
                continue
            stamp = datetime.fromisoformat(row["sold_at"])
            gross = row["unit_price"] * row["quantity"]
            header = tuple(row[k] for k in "sold_at store payment channel status customer_id".split())
            if (not all(str(v) for v in row.values())
                    or row["store"] not in STORES or row["status"] not in ("Cancelada", "Concluída")
                    or min(item, row["sale_id"], row["quantity"], row["unit_price"]) <= 0
                    or row["quantity"] > 50 or row["unit_cost"] < 0
                    or row["size_ml"] not in (300, 500)
                    or not 0 <= row["discount"] <= gross or row["total"] != gross - row["discount"]
                    or orders.setdefault(row["sale_id"], header) != header):
                raise ValueError(f"Item inválido {item}")
            seen[item] = row.copy()
            yield dict(row, day=stamp.date().isoformat(), hour=stamp.hour,
                       gross=gross, cost=row["unit_cost"] * row["quantity"])
    if not seen:
        raise ValueError("Base vazia")


if __name__ == "__main__":
    export()

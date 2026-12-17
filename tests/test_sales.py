import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path

from sales import extract, generate
from warehouse import replace_snapshot


class Snapshot(unittest.TestCase):
    def test_validation(self):
        row = next(generate())
        self.assertEqual(row, next(generate()))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "items.csv"
            for changes in ({}, {"quantity": -1}, {"total": -1}, {"store": ""}):
                with path.open("w") as stream:
                    writer = csv.DictWriter(stream, fieldnames=row)
                    writer.writeheader()
                    writer.writerows([dict(row, **changes)] * 2)
                if changes:
                    with self.assertRaises(ValueError):
                        list(extract(path))
                else:
                    self.assertEqual(len(list(extract(path))), 1)

    def test_star(self):
        from sales import export
        with tempfile.TemporaryDirectory() as folder, sqlite3.connect(":memory:") as db:
            path = Path(folder) / "items.csv"
            export(path)
            db.execute("PRAGMA foreign_keys=ON")

            def execute(sql, params):
                if isinstance(params, list):
                    db.executemany(sql, params)
                else:
                    db.execute(sql, params)

            replace_snapshot(execute, extract(path))
            replace_snapshot(execute, extract(path))
            self.assertEqual(db.execute("SELECT count(*) FROM monthly").fetchone()[0], 24)
            self.assertGreater(db.execute("SELECT count(*) FROM sales").fetchone()[0], 100000)
            print(db.execute("SELECT store,sum(total),count(distinct sale_id),sum(cost) FROM sales WHERE status='Concluída' GROUP BY store").fetchall())

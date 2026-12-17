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

    def test_schema_drift(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "items.csv"
            path.write_text("item_id,unexpected\n1,2\n")
            with self.assertRaisesRegex(ValueError, "Cabeçalho"):
                list(extract(path))
            path.write_text(",".join(next(generate()))+"\n"+","*25+"\n")
            with self.assertRaisesRegex(ValueError, "excedentes"):
                list(extract(path))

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

            query = "SELECT count(*), sum(total), sum(cost) FROM sales"
            replace_snapshot(execute, extract(path))
            first = db.execute(query).fetchone()
            replace_snapshot(execute, extract(path))
            self.assertEqual(first, db.execute(query).fetchone())
            self.assertEqual(db.execute("SELECT count(*) FROM monthly").fetchone()[0], 24)
            self.assertEqual(first[0], 146051)
            totals = db.execute(
                "SELECT count(distinct sale_id),sum(total) FROM sales WHERE status='Concluída'"
            ).fetchone()
            self.assertEqual(totals, (87859, 341767880))

            db.commit()
            rows = extract(path)
            row = next(rows)
            rows.close()
            with self.assertRaises(sqlite3.IntegrityError), db:
                replace_snapshot(execute, [row, row])
            self.assertEqual(db.execute(query).fetchone(), first)

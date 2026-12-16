import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from generate_data import generate_transactions
from run_pipeline import QUERIES, build_database


class TestSuperstoreRebuild(unittest.TestCase):
    def test_generator_count_and_determinism(self):
        first = generate_transactions(9900, seed=42)
        second = generate_transactions(9900, seed=42)
        self.assertEqual(len(first), 9900)
        self.assertTrue(first.equals(second))
        self.assertTrue(first["order_id"].is_unique)

    def test_generated_values_are_valid(self):
        frame = generate_transactions(500, seed=1)
        self.assertTrue((frame["quantity"] > 0).all())
        self.assertTrue(frame["discount"].between(0, 0.99).all())
        self.assertTrue((frame["sales"] > 0).all())
        self.assertFalse(frame.isna().any().any())

    def test_sql_queries_run_and_reconcile(self):
        frame = generate_transactions(1000, seed=2)
        with tempfile.TemporaryDirectory() as tmp:
            connection = build_database(frame, Path(tmp) / "test.db")
            cursor = connection.execute(QUERIES["headline_totals"])
            transactions, total_sales = cursor.fetchone()[:2]
            self.assertEqual(transactions, 1000)
            self.assertAlmostEqual(total_sales, round(frame["sales"].sum(), 2), places=1)
            for query in QUERIES.values():
                rows = connection.execute(query).fetchall()
                self.assertGreater(len(rows), 0)
            connection.close()


if __name__ == "__main__":
    unittest.main()

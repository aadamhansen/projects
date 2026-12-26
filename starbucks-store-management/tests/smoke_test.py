"""Opt-in checks for a disposable database imported from sql/starbucks.sql.

Requires RUN_STARBUCKS_TESTS=1 and TEST_MYSQL_PASSWORD. Creates customer 7 and
updates a product through the original console; do not run against personal data.
"""
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get("RUN_STARBUCKS_TESTS") == "1",
                     "Requires a disposable MySQL database")
class StarbucksSmokeTests(unittest.TestCase):
    def test_imported_database_and_console(self):
        import mysql.connector
        password = os.environ["TEST_MYSQL_PASSWORD"]
        connection = mysql.connector.connect(host="localhost", user="root",
                                             password=password, database="starbucks")
        self.addCleanup(connection.close)
        cursor = connection.cursor()
        self.addCleanup(cursor.close)
        cursor.execute("SHOW TABLES")
        self.assertTrue({"customer", "customerorder", "employee", "orderdetail",
                         "payment", "product", "ordertotals"}.issubset(
                             {row[0] for row in cursor.fetchall()}))
        cursor.execute("SELECT report3_order_total(1)")
        self.assertEqual(str(cursor.fetchone()[0]), "13.00")
        cursor.execute("CALL report3_customer_payments(1, @o_total)")
        while cursor.nextset():
            pass
        cursor.execute("SELECT @o_total")
        self.assertEqual(str(cursor.fetchone()[0]), "10.00")
        cursor.execute("SELECT COUNT(*), SUM(amount) FROM payment WHERE DATE(payment_datetime) = '2026-02-12'")
        count, amount = cursor.fetchone()
        self.assertEqual((count, str(amount)), (2, "15.00"))
        connection.rollback()
        answers = [password,
                   "", "1", "", "1", "", "Coffee", "", "Completed",
                   "", "", "", "1", "", "1",
                   "", "7", "Demo", "User", "demo7@example.com", "202-555-0107",
                   "", "1", "", "2026-02-12", "", "1", "6.25", ""]
        result = subprocess.run([sys.executable, "console.py"], cwd=ROOT,
                                input="\n".join(answers) + "\n", text=True,
                                capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("MySQL error:", result.stdout)
        self.assertIn("All Report 3 sections finished.", result.stdout)
        self.assertIn("Customer profile saved.", result.stdout)
        self.assertIn("Decimal('15.00')", result.stdout)
        cursor.execute("SELECT email FROM customer WHERE customer_id = 7")
        self.assertEqual(cursor.fetchone()[0], "demo7@example.com")
        cursor.execute("SELECT current_price FROM product WHERE product_id = 1")
        self.assertEqual(str(cursor.fetchone()[0]), "6.25")
        cursor.execute("SELECT co.order_id FROM customerorder co LEFT JOIN payment p ON co.order_id = p.order_id WHERE p.payment_id IS NULL")
        self.assertEqual(cursor.fetchall(), [(6,)])


if __name__ == "__main__":
    unittest.main()

"""
Starbucks Store Management System - Report 3
Adam Hansen and Elijah Smith
"""

# 1-0 and 3-0: Program header (shared by all sections)
import datetime
from getpass import getpass

import mysql.connector


def section(title):
    """Separate the output so each section is easy to screenshot."""
    input("\nPress Enter to continue to " + title + "...")
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def show_results(cursor):
    """Display rows in the tuple format used in the report screenshots."""
    rows = cursor.fetchall()
    if not rows:
        print("No matching records.")
    for row in rows:
        print(row)


def read_id(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
        except ValueError:
            pass
        print("Enter a positive whole number.")


def read_text(prompt, max_length):
    while True:
        value = input(prompt).strip()
        if value and len(value) <= max_length:
            return value
        print("Enter 1 to", max_length, "characters.")


def main():
    cnx = None
    cursor = None
    try:
        cnx = mysql.connector.connect(
            host="localhost",
            user="root",
            password=getpass("Enter MySQL password: "),
            database="starbucks"
        )
        cursor = cnx.cursor()
        print("Connected to the Starbucks database.")

        # 1-1: Query 1 (Report 2, 5-2 Query 1)
        # Show orders and customer names for an entered customer ID.
        section("1-1: Query 1 - Orders for a customer")
        customer_id = read_id("Enter customer ID (example: 1): ")
        query = """
            SELECT customerorder.order_id,
                   customer.first_name, customer.last_name
            FROM customer, customerorder
            WHERE customerorder.customer_id = customer.customer_id
              AND customer.customer_id = %s
            ORDER BY customerorder.order_id
        """
        cursor.execute(query, (customer_id,))
        show_results(cursor)

        # 1-2: Query 2 (Report 2, 5-2 Query 2)
        # Show product names and quantities for an entered order ID.
        section("1-2: Query 2 - Products in an order")
        order_id = read_id("Enter order ID (example: 1): ")
        query = """
            SELECT orderdetail.order_id, product.name, orderdetail.quantity
            FROM orderdetail, product
            WHERE product.product_id = orderdetail.product_id
              AND orderdetail.order_id = %s
            ORDER BY orderdetail.line_number
        """
        cursor.execute(query, (order_id,))
        show_results(cursor)

        # 1-3: Query 3 (Report 2, 5-2 Query 3)
        # Use WITH to show products in the entered category.
        section("1-3: Query 3 - Products by category")
        category = input("Enter category (example: Coffee): ").strip()
        query = """
            WITH CategoryProducts AS (
                SELECT * FROM product WHERE category = %s
            )
            SELECT * FROM CategoryProducts ORDER BY product_id
        """
        cursor.execute(query, (category,))
        show_results(cursor)

        # 1-4: Query 4 (Report 2, 5-2 Query 4)
        # Use WITH to show orders with the entered status.
        section("1-4: Query 4 - Orders by status")
        status = input("Enter status (example: Completed): ").strip()
        query = """
            WITH StatusOrders AS (
                SELECT * FROM customerorder WHERE status = %s
            )
            SELECT * FROM StatusOrders ORDER BY order_id
        """
        cursor.execute(query, (status,))
        show_results(cursor)

        # 1-5: Query 5 (Report 2, 5-2 Query 5)
        # Calculate each order total from quantities and historical item prices.
        section("1-5: Query 5 - Order totals")
        query = """
            SELECT order_id, SUM(quantity * item_price) AS total
            FROM orderdetail
            GROUP BY order_id
            ORDER BY order_id
        """
        cursor.execute(query)
        show_results(cursor)

        # 1-6: Query 6 (Report 2, 5-2 Query 6)
        # Count orders for each customer who has placed an order.
        section("1-6: Query 6 - Order counts by customer")
        query = """
            SELECT customer_id, COUNT(*) AS number_of_orders
            FROM customerorder
            GROUP BY customer_id
            ORDER BY customer_id
        """
        cursor.execute(query)
        show_results(cursor)

        # 2-1: Define and call a stored function.
        # Return the selected order's total, or 0 if it has no detail rows.
        section("2-1: Stored function - Calculate an order total")
        cursor.execute("""
            SELECT COUNT(*) FROM information_schema.routines
            WHERE routine_schema = DATABASE()
              AND routine_name = 'report3_order_total'
              AND routine_type = 'FUNCTION'
        """)
        if cursor.fetchone()[0] == 0:
            # DELIMITER is not needed: this entire definition is one execute().
            cursor.execute("""
                CREATE FUNCTION report3_order_total(p_order_id INT)
                RETURNS DECIMAL(10,2)
                READS SQL DATA
                SQL SECURITY INVOKER
                BEGIN
                    DECLARE v_total DECIMAL(10,2);
                    SELECT IFNULL(SUM(quantity * item_price), 0)
                    INTO v_total
                    FROM orderdetail
                    WHERE order_id = p_order_id;
                    RETURN v_total;
                END
            """)
            print("Created function report3_order_total.")
        order_id = read_id("Enter order ID (example: 1): ")
        cursor.execute("""
            SELECT order_id, report3_order_total(order_id) AS order_total
            FROM customerorder WHERE order_id = %s
        """, (order_id,))
        show_results(cursor)

        # 2-2: Define and call a stored procedure with an OUT parameter.
        # Sum payments received for the selected customer's orders.
        section("2-2: Stored procedure - Customer payments received")
        cursor.execute("""
            SELECT COUNT(*) FROM information_schema.routines
            WHERE routine_schema = DATABASE()
              AND routine_name = 'report3_customer_payments'
              AND routine_type = 'PROCEDURE'
        """)
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                CREATE PROCEDURE report3_customer_payments(
                    IN p_customer_id INT,
                    OUT o_total DECIMAL(10,2)
                )
                READS SQL DATA
                SQL SECURITY INVOKER
                BEGIN
                    SELECT IFNULL(SUM(payment.amount), 0)
                    INTO o_total
                    FROM payment
                    JOIN customerorder
                      ON payment.order_id = customerorder.order_id
                    WHERE customerorder.customer_id = p_customer_id;
                END
            """)
            print("Created procedure report3_customer_payments.")
        customer_id = read_id("Enter customer ID (example: 1): ")
        cursor.execute("SELECT customer_id FROM customer WHERE customer_id = %s",
                       (customer_id,))
        if cursor.fetchone() is None:
            print("Customer not found.")
        else:
            cursor.execute("CALL report3_customer_payments(%s, @o_total)",
                           (customer_id,))
            # Consume the CALL's result sets before executing another statement.
            while cursor.nextset():
                pass
            cursor.execute("SELECT @o_total AS total_payments_received")
            show_results(cursor)

        # 3-1: Business task 1 - Create a customer profile.
        # Insert a new customer and display the saved profile.
        section("3-1: Task 1 - Create a customer profile")
        print("This task saves a new customer in your database.")
        print("Use a new customer ID and an email that is not already registered.")
        while True:
            customer_id = read_id("New customer ID (example: 4 on first run): ")
            first_name = read_text("First name: ", 50)
            last_name = read_text("Last name: ", 50)
            email = read_text("Email: ", 100)
            phone = read_text("Phone: ", 20)
            try:
                cursor.execute("""
                    INSERT INTO customer
                        (customer_id, first_name, last_name, email, phone)
                    VALUES (%s, %s, %s, %s, %s)
                """, (customer_id, first_name, last_name, email, phone))
                cnx.commit()
                break
            except mysql.connector.IntegrityError:
                cnx.rollback()
                print("Customer ID or email already exists. Enter new details.")
        print("Customer profile saved.")
        cursor.execute("SELECT * FROM customer WHERE customer_id = %s",
                       (customer_id,))
        show_results(cursor)

        # 3-2: Business task 2 - Display an itemized order receipt.
        section("3-2: Itemized receipt")
        order_id = read_id("Enter order ID (example: 1): ")
        cursor.execute("""
            SELECT co.order_id, co.order_datetime, co.status,
                   c.first_name, c.last_name
            FROM customerorder AS co
            JOIN customer AS c ON co.customer_id = c.customer_id
            WHERE co.order_id = %s
        """, (order_id,))
        orders = cursor.fetchall()
        if not orders:
            print("Order not found.")
        else:
            print("Order information:")
            for row in orders:
                print(row)
            cursor.execute("""
                SELECT p.name, od.quantity, od.item_price,
                       od.quantity * od.item_price AS line_total
                FROM orderdetail AS od
                JOIN product AS p ON od.product_id = p.product_id
                WHERE od.order_id = %s
                ORDER BY od.line_number
            """, (order_id,))
            print("Product, quantity, item price, line total:")
            show_results(cursor)
            cursor.execute("SELECT report3_order_total(%s)", (order_id,))
            print("Item total:")
            show_results(cursor)
            cursor.execute("""
                SELECT amount, method, payment_datetime
                FROM payment WHERE order_id = %s
            """, (order_id,))
            payments = cursor.fetchall()
            print("Recorded payment:")
            if payments:
                for row in payments:
                    print(row)
            else:
                print("No payment recorded.")

        # 3-3: Business task 3 - Daily payments received report.
        # Show payments on a selected date, their count, and total received.
        section("3-3: Task 3 - Daily payments received report")
        while True:
            day = input("Enter date YYYY-MM-DD (example: 2026-02-12): ").strip()
            try:
                datetime.datetime.strptime(day, "%Y-%m-%d")
                break
            except ValueError:
                print("Enter a valid date using YYYY-MM-DD.")
        cursor.execute("""
            SELECT payment_id, order_id, amount, method, payment_datetime
            FROM payment
            WHERE DATE(payment_datetime) = %s
            ORDER BY payment_datetime, payment_id
        """, (day,))
        print("Payments:")
        show_results(cursor)
        cursor.execute("""
            SELECT COUNT(*) AS payment_count,
                   IFNULL(SUM(amount), 0) AS total_received
            FROM payment WHERE DATE(payment_datetime) = %s
        """, (day,))
        print("Payment count, total received:")
        show_results(cursor)

        # 3-4: Extra-credit task 4 - Update a product's current price.
        section("3-4: Update a product price")
        cursor.execute(
            "SELECT product_id, name, current_price FROM product ORDER BY product_id"
        )
        show_results(cursor)
        product_id = read_id("Enter product ID: ")
        cursor.execute("SELECT product_id FROM product WHERE product_id = %s",
                       (product_id,))
        if cursor.fetchone() is None:
            print("Product not found.")
        else:
            from decimal import Decimal, InvalidOperation
            while True:
                try:
                    new_price = Decimal(input("Enter new price: ").strip())
                    if (new_price.is_finite()
                            and Decimal("0") <= new_price <= Decimal("99999999.99")
                            and new_price == new_price.quantize(Decimal("0.01"))):
                        break
                except InvalidOperation:
                    pass
                print("Enter a nonnegative price with at most two decimal places.")
            cursor.execute("""
                UPDATE product
                SET current_price = %s
                WHERE product_id = %s
            """, (new_price, product_id))
            cnx.commit()
            cursor.execute("""
                SELECT product_id, name, current_price
                FROM product WHERE product_id = %s
            """, (product_id,))
            show_results(cursor)

        # 3-5: Extra-credit task 5 - Find orders without a recorded payment.
        section("3-5: Orders without a recorded payment")
        cursor.execute("""
            SELECT co.order_id, co.order_datetime, co.status,
                   c.first_name, c.last_name, c.phone
            FROM customerorder AS co
            JOIN customer AS c ON co.customer_id = c.customer_id
            LEFT JOIN payment AS p ON co.order_id = p.order_id
            WHERE p.payment_id IS NULL
            ORDER BY co.order_id
        """)
        unpaid_orders = cursor.fetchall()
        if unpaid_orders:
            for row in unpaid_orders:
                print(row)
        else:
            print("All orders have a recorded payment.")

        print("\nAll Report 3 sections finished.")

    except mysql.connector.Error as error:
        if cnx is not None:
            cnx.rollback()
        print("MySQL error:", error)
    except (KeyboardInterrupt, EOFError):
        if cnx is not None:
            cnx.rollback()
        print("\nProgram stopped.")
    finally:
        # 1-N and 3-N: Close the shared cursor and connection at the end.
        if cursor is not None:
            cursor.close()
        if cnx is not None:
            cnx.close()
            print("Connection closed.")


if __name__ == "__main__":
    main()

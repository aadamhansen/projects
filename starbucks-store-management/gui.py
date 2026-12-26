# Starbucks Store Management
# Extra Credit - GUI
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import mysql.connector

connection = None


def connect_database():
    global connection
    try:
        new_connection = mysql.connector.connect(
            host="localhost", user="root", database="starbucks",
            password=password.get(), connection_timeout=5
        )
        if connection is not None:
            connection.close()
        connection = new_connection
        password.delete(0, tk.END)
        status.config(text="Connected to starbucks")
    except mysql.connector.Error as error:
        messagebox.showerror("Connection error", str(error))


def show_results(cursor, heading):
    output.insert(tk.END, heading + "\n")
    output.insert(tk.END, " | ".join(cursor.column_names) + "\n")
    rows = cursor.fetchall()
    for row in rows:
        output.insert(tk.END, str(row) + "\n")
    if not rows:
        output.insert(tk.END, "No matching records.\n")
    output.insert(tk.END, "\n")


def run_task():
    if connection is None or not connection.is_connected():
        messagebox.showerror("Connection required", "Connect to MySQL first.")
        return
    cursor = None
    try:
        output.delete("1.0", tk.END)
        cursor = connection.cursor()
        if tabs.index(tabs.select()) == 0:
            # Task 1: Create a customer and display the saved profile.
            values = [entry.get().strip() for entry in customer_entries]
            if not all(values):
                raise ValueError("Fill in all customer fields.")
            values[0] = int(values[0])
            if values[0] <= 0:
                raise ValueError("Customer ID must be a positive whole number.")
            cursor.execute("""
                INSERT INTO customer
                (customer_id, first_name, last_name, email, phone)
                VALUES (%s, %s, %s, %s, %s)
            """, tuple(values))
            connection.commit()
            output.insert(tk.END, "Customer saved.\n")
            cursor.execute("SELECT * FROM customer WHERE customer_id = %s", (values[0],))
            show_results(cursor, "Customer profile")
        else:
            # Task 2: Display an itemized receipt and recorded payments.
            selected_id = int(order_id.get().strip())
            if selected_id <= 0:
                raise ValueError("Order ID must be a positive whole number.")
            cursor.execute("""
                SELECT co.order_id, co.order_datetime, co.status,
                       c.first_name, c.last_name
                FROM customerorder AS co
                JOIN customer AS c ON co.customer_id = c.customer_id
                WHERE co.order_id = %s
            """, (selected_id,))
            order = cursor.fetchone()
            if order is None:
                raise ValueError("Order not found.")
            output.insert(tk.END, "Order ID | Date | Status | First name | Last name\n")
            output.insert(tk.END, str(order) + "\n\n")
            cursor.execute("""
                SELECT p.name, od.quantity, od.item_price,
                       od.quantity * od.item_price AS line_total
                FROM orderdetail AS od
                JOIN product AS p ON od.product_id = p.product_id
                WHERE od.order_id = %s ORDER BY od.line_number
            """, (selected_id,))
            show_results(cursor, "Purchased items")
            cursor.execute("""
                SELECT IFNULL(SUM(quantity * item_price), 0) AS order_total
                FROM orderdetail WHERE order_id = %s
            """, (selected_id,))
            show_results(cursor, "Order total")
            cursor.execute("""
                SELECT amount, method, payment_datetime
                FROM payment WHERE order_id = %s
            """, (selected_id,))
            show_results(cursor, "Recorded payments")
    except ValueError as error:
        messagebox.showerror("Check input", str(error))
    except mysql.connector.Error as error:
        connection.rollback()
        messagebox.showerror("Database error", str(error))
    finally:
        if cursor is not None:
            cursor.close()


def close_window():
    if connection is not None:
        connection.close()
    window.destroy()


window = tk.Tk()
window.title("Starbucks - Tasks 1 and 2")
window.geometry("800x650")
login = tk.Frame(window)
login.pack(pady=10)
tk.Label(login, text="MySQL password:").pack(side="left")
password = tk.Entry(login, show="*")
password.pack(side="left", padx=5)
tk.Button(login, text="Connect", command=connect_database).pack(side="left")
status = tk.Label(window, text="Not connected")
status.pack()

tabs = ttk.Notebook(window)
tabs.pack(fill="x", padx=10, pady=10)
customer_tab = tk.Frame(tabs)
receipt_tab = tk.Frame(tabs)
tabs.add(customer_tab, text="Task 1: Create customer")
tabs.add(receipt_tab, text="Task 2: Itemized receipt")
customer_entries = []
for row, label in enumerate(["Customer ID", "First name", "Last name", "Email", "Phone"]):
    tk.Label(customer_tab, text=label).grid(row=row, column=0, padx=5, pady=3)
    entry = tk.Entry(customer_tab, width=35)
    entry.grid(row=row, column=1, padx=5, pady=3)
    customer_entries.append(entry)
tk.Label(receipt_tab, text="Order ID").pack(side="left", padx=5, pady=10)
order_id = tk.Entry(receipt_tab)
order_id.pack(side="left")
tk.Button(window, text="Run selected task", command=run_task).pack(pady=5)
output = ScrolledText(window, wrap="word", font=("Consolas", 10))
output.pack(fill="both", expand=True, padx=10, pady=10)
window.protocol("WM_DELETE_WINDOW", close_window)
window.mainloop()

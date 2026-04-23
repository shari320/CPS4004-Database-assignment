import sqlite3
import hashlib

import datetime

current_user_id = None

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

import sqlite3

def setup_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        role TEXT
    )
    """)

    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def log_action(user_id, action):
    timestamp = datetime.datetime.now()

    cursor.execute("""
    INSERT INTO Logs (user_id, action, timestamp)
    VALUES (?, ?, ?)
    """, (user_id, action, str(timestamp)))

    conn.commit()

def register():
    username = input("Create username: ")
    password = input("Create password: ")
    role = input("Role (admin/staff): ")

    hashed = hash_password(password)

    cursor.execute("""
    INSERT INTO Users (username, password_hash, role)
    VALUES (?, ?, ?)
    """, (username, hashed, role))

    conn.commit()
    print("User registered")


def login():
    username = input("Username: ")
    password = input("Password: ")

    hashed = hash_password(password)

    cursor.execute("""
    SELECT user_id, role FROM Users
    WHERE username=? AND password_hash=?
    """, (username, hashed))

    return cursor.fetchone()

def add_shipment(user_id):
    order = input("Order Number: ")

    if not order.strip():
        print("Order number cannot be empty")
        return

    sender = input("Sender: ")
    receiver = input("Receiver: ")
    status = "In Transit"
    delivery_date = input("Delivery Date (YYYY-MM-DD): ")
    driver_id = input("Driver ID: ")
    vehicle_id = input("Vehicle ID: ")
    warehouse_id = input("Warehouse ID: ")

    try:
        cost = float(input("Cost: "))
        if cost <= 0:
            print("Cost must be positive")
            return
    except ValueError:
        print("Invalid cost input")
        return

    cursor.execute("""
    INSERT INTO Shipments 
    (order_number, sender, receiver, status, delivery_date, driver_id, vehicle_id, warehouse_id, cost)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (order, sender, receiver, status, delivery_date, driver_id, vehicle_id, warehouse_id, cost))

    conn.commit()
    print("Shipment added")

    log_action(user_id, f"Added shipment {order}")

# insert the shipment into the database

def update_shipment_status(user_id):
    order = input("Order Number: ")
    new_status = input("New Status: ")

    cursor.execute("""
    UPDATE Shipments
    SET status = ?
    WHERE order_number = ?
    """, (new_status, order))

    conn.commit()
    print("Status updated")

    log_action(user_id, f"Updated shipment {order}")


def search_shipment(user_id):
    order = input("Enter Order Number: ")

    cursor.execute("""
    SELECT * FROM Shipments WHERE order_number=?
    """, (order,))

    result = cursor.fetchone()

    if result:
        print(result)
    else:
        print("Not found")

    log_action(user_id, f"Searched shipment {order}")


def view_shipments(user_id):
    cursor.execute("""
    SELECT shipment_id, order_number, sender, receiver, status, delivery_date, driver_id, vehicle_id, warehouse_id, cost 
    FROM Shipments
    """)
    rows = cursor.fetchall()

    print("\n--- SHIPMENTS ---")

    for row in rows:
        print(f"""
ID: {row[0]}
Order: {row[1]}
Sender: {row[2]}
Receiver: {row[3]}
Status: {row[4]}
Delivery Date: {row[5]}
Driver ID: {row[6]}
Vehicle ID: {row[7]}
Warehouse ID: {row[8]}
Cost: £{row[9]}
------------------------
""")

    log_action(user_id, "Viewed shipments")

def delete_shipment(user_id):
    order = input("Order Number to delete: ")

    cursor.execute("""
    DELETE FROM Shipments WHERE order_number=?
    """, (order,))

    conn.commit()

    print("Shipment deleted")
    log_action(user_id, f"Deleted shipment {order}")

def add_inventory(user_id):
    item_name = input("Item Name: ").strip()
    if not item_name:
        print("Item name cannot be empty")
        return

    try:
        quantity_input = input("Quantity: ").strip()
        reorder_input = input("Reorder Level: ").strip()
        warehouse_input = input("Warehouse ID: ").strip()

        if not quantity_input or not reorder_input or not warehouse_input:
            print("Fields cannot be empty")
            return

        quantity = int(quantity_input)
        reorder_level = int(reorder_input)
        warehouse_id = int(warehouse_input)

        if quantity < 0 or reorder_level < 0:
            print("Values cannot be negative")
            return

    except ValueError:
        print("Please enter valid numbers")
        return

    cursor.execute("""
    INSERT INTO Inventory (warehouse_id, item_name, quantity, reorder_level)
    VALUES (?, ?, ?, ?)
    """, (warehouse_id, item_name, quantity, reorder_level))

    conn.commit()
    print("Inventory item added")

    log_action(user_id, f"Added inventory item {item_name}")

def view_inventory(user_id):
    cursor.execute("""
    SELECT item_id, item_name, quantity, reorder_level, warehouse_id
    FROM Inventory
    """)
    rows = cursor.fetchall()

    print("\n--- INVENTORY ---")
    for row in rows:
        print(f"""
ID: {row[0]}
Item: {row[1]}
Quantity: {row[2]}
Reorder Level: {row[3]}
Warehouse ID: {row[4]}
------------------------
""")

    log_action(user_id, "Viewed inventory")

def menu(user_id, role):
    while True:
        print("\n--- MENU ---")
        print("1. Add Shipment")
        print("2. View Shipments")
        print("3. Search Shipment")
        print("4. Update Shipment Status")

        if role == "admin":
            print("5. Delete Shipment")
            print("6. Add Inventory")
            print("7. View Inventory")
            print("8. Exit")
        else:
            print("5. Add Inventory")
            print("6. View Inventory")
            print("7. Exit")

        choice = input("Choose: ")

        if choice == "1":
            add_shipment(user_id)

        elif choice == "2":
            view_shipments(user_id)

        elif choice == "3":
            search_shipment(user_id)

        elif choice == "4":
            update_shipment_status(user_id)

        elif choice == "5" and role == "admin":
            delete_shipment(user_id)

        elif (choice == "5" and role != "admin"):
            add_inventory(user_id)

        elif (choice == "6" and role == "admin"):
            add_inventory(user_id)

        elif (choice == "6" and role != "admin"):
            view_inventory(user_id)

        elif (choice == "7" and role == "admin"):
            view_inventory(user_id)

        elif choice == "8" and role == "admin":
            break

        elif choice == "7" and role != "admin":
            break

        else:
            print("Invalid or unauthorised option")

def setup_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        role TEXT
    )
    """)

    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT,
        timestamp TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()

while True:
    print("\n1. Register")
    print("2. Login")

    choice = input("Choose: ")

    if choice == "1":
        register()

    elif choice == "2":
        user = login()

        if user:
            user_id = user[0]
            role = user[1]

            print("Login success")

            log_action(user_id, "User logged in")

            menu(user_id, role)

            break   # THIS is correct here (inside loop)

        else:
            print("Login failed")

conn.close()

 
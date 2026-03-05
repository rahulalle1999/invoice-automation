import sqlite3

conn = sqlite3.connect("inventory.db")
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS inventory")

cur.execute("""
CREATE TABLE inventory(
name TEXT,
quantity INTEGER
)
""")

items = [
("WidgetA", 15),
("WidgetB", 10),
("GadgetX", 5)
]

cur.executemany("INSERT INTO inventory VALUES (?,?)", items)

conn.commit()
conn.close()

print("Inventory database created")
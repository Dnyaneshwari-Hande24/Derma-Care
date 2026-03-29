import sqlite3

# connect database
conn = sqlite3.connect("dermacare.db")
cursor = conn.cursor()

# create table with ALL necessary columns
cursor.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease TEXT,
    confidence REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()
print("Database updated with confidence and timestamp columns!")
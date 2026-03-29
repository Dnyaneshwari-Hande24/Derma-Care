import sqlite3

def check_db():
    try:
        conn = sqlite3.connect("dermacare.db")
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(predictions)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"Current columns: {columns}")
        
        # Mandatory columns for the new history UI
        required = ["risk", "image_path"]
        for col in required:
            if col not in columns:
                print(f"Adding missing column: {col}")
                cursor.execute(f"ALTER TABLE predictions ADD COLUMN {col} TEXT")
                print(f"Column {col} added.")
        
        conn.commit()
        conn.close()
        print("Database migration check complete.")
    except Exception as e:
        print(f"Migration Error: {e}")

if __name__ == "__main__":
    check_db()

import sqlite3

def print_table(cursor, table_name):
    print(f"\n--- Table: {table_name} ---")
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    
    # Get column names
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [col[1] for col in cursor.fetchall()]
    
    if not rows:
        print("No data found.")
        return
        
    # Print headers
    header = " | ".join(columns)
    print(header)
    print("-" * len(header))
    
    # Print rows
    for row in rows:
        print(" | ".join(str(item) for item in row))

if __name__ == "__main__":
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    
    try:
        print_table(cursor, "users")
        print_table(cursor, "login_logs")
    except Exception as e:
        print("Error reading database:", e)
    finally:
        conn.close()

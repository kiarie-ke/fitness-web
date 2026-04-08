import sqlite3

def run_migrations():
    conn = sqlite3.connect('workout_app.db')
    cursor = conn.cursor()

    queries = [
        "ALTER TABLE users ADD COLUMN weight_unit VARCHAR DEFAULT 'kg'",
        "ALTER TABLE users ADD COLUMN bodyweight FLOAT DEFAULT 0.0",
        "ALTER TABLE users ADD COLUMN default_timer INTEGER DEFAULT 60",
        "ALTER TABLE workouts ADD COLUMN muscle_group VARCHAR DEFAULT 'Other'",
        "ALTER TABLE workouts ADD COLUMN category VARCHAR DEFAULT 'Other'"
    ]

    for q in queries:
        try:
            cursor.execute(q)
            print(f"Successfully ran: {q}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"Column already exists: {q}")
            else:
                print(f"Error running {q}: {e}")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    run_migrations()

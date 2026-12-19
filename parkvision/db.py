import sqlite3
from parkvision.models import load_config

# Creates the connection to the database
def connect_to_db(db_path):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    return connection

# Creates the three main tables the app uses, one for all the analyses, one for
# spot results in every photo and one for the occupancy periods
def init_db(db_path):
    connection = connect_to_db(db_path)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY,
            lot TEXT NOT NULL,
            day TEXT NOT NULL,
            model TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.execute("""
            CREATE TABLE IF NOT EXISTS spot_detection_results (
                id INTEGER PRIMARY KEY,
                analysis_id INTEGER NOT NULL REFERENCES analyses(id),
                spot_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                state TEXT NOT NULL,
                true_label TEXT,
                coverage REAL
            )
        """)

    connection.execute("""
            CREATE TABLE IF NOT EXISTS occupancy_periods (
                id INTEGER PRIMARY KEY,
                analysis_id INTEGER NOT NULL REFERENCES analyses(id),
                spot_id INTEGER NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                minutes REAL NOT NULL
            )
        """)

    connection.commit()
    connection.close()

### just for testing - init_db will be called in app.py
def main():
    config = load_config()
    init_db(config["db_path"])
    print(f"Connected succesfuly to {config['db_path']}")
    print("Database ready")

if __name__ == "__main__":
    main()


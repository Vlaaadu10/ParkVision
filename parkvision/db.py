import sqlite3
from parkvision.models import load_config
from datetime import datetime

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

## Create one row in the analyses table and return the id
def create_analysis(db_path, lot, day, model_name):
    connection = connect_to_db(db_path)
    cursor = connection.execute(
        "INSERT INTO analyses (lot, day, model, created_at) VALUES (?, ?, ?, ?)",
        (lot, day, model_name, datetime.now().isoformat()),
    )
    connection.commit()
    analysis_id = cursor.lastrowid
    connection.close()
    return analysis_id

## Save the spot results of an existing analysis in the db 
def save_spot_results(db_path, analysis_id, results):
    connection = connect_to_db(db_path)
    rows = []
    for r in results:
        rows.append((analysis_id, r["spot_id"], r["timestamp"].isoformat(),
                     r["state"], r["true_label"], r["coverage"]))
    connection.executemany(
        "INSERT INTO spot_detection_results "
        "(analysis_id, spot_id, timestamp, state, true_label, coverage) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )
    connection.commit()
    connection.close()

## Save the analysis of one image
def save_image_analysis(db_path, frame, results, model_name):
    analysis_id = create_analysis(db_path, frame["lot"], frame["day"], model_name)
    save_spot_results(db_path, analysis_id, results)
    return analysis_id

## Returns the latest analysis with how many spots were occupied
def recent_analyses(db_path, limit=10):
    connection = connect_to_db(db_path)
    rows = connection.execute(
        "SELECT a.id, a.lot, a.day, a.model, a.created_at, "
        "       SUM(r.state = 'occupied') AS occupied, COUNT(*) AS total "
        "FROM analyses a JOIN spot_detection_results r ON r.analysis_id = a.id "
        "GROUP BY a.id ORDER BY a.id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    connection.close()
    return [dict(row) for row in rows]

# Stores all occupancy periods for a given analysis
def save_periods(db_path, analysis_id, periods):
    connection = connect_to_db(db_path)
    rows = []

    for period in periods:
        rows.append((analysis_id, period["spot_id"], period["start"].isoformat(),
                    period["end"].isoformat(), period["minutes"]))

    connection.executemany(
        """
        INSERT INTO occupancy_periods
        (analysis_id, spot_id, start_time, end_time, minutes)
        VALUES (?, ?, ?, ?, ?)
        """, rows)

    connection.commit()
    connection.close()

# Extracts info for all spots in the given analysis and formats fields accordingly
# for the timeline functions
def load_spot_results(db_path, analysis_id):
    connection = connect_to_db(db_path)

    rows = connection.execute(
        """
        SELECT spot_id, timestamp, state, true_label, coverage
        FROM spot_detection_results
        WHERE analysis_id = ?
        ORDER BY timestamp, spot_id
        """, (analysis_id,)
    ).fetchall()

    connection.close()

    results = [dict(row) for row in rows]

    for result in results:
        parsed_date = datetime.fromisoformat(result["timestamp"])
        result["timestamp"] = parsed_date

    return results

# Extracts info for all periods in he given analysis to be downloaded as a CSV file
def load_periods(db_path, analysis_id):
    connection = connect_to_db(db_path)

    rows = connection.execute(
        """
        SELECT spot_id, start_time, end_time, minutes
        FROM occupancy_periods
        WHERE analysis_id = ?
        ORDER BY start_time, spot_id
    """, (analysis_id,)
    ).fetchall()

    connection.close()

    return [dict(row) for row in rows]

# Extracts all analyses in a day in a parking lot so they can be
# reviewed in the app
def list_day_analyses(db_path, lot, day):
    connection = connect_to_db(db_path)

    rows = connection.execute(
        """
        SELECT a.id, a.created_at, a.model
        FROM analyses AS a
        JOIN spot_detection_results AS r
        ON a.id = r.analysis_id
        WHERE a.lot = ? AND a.day = ?
        GROUP BY a.id
        HAVING COUNT(DISTINCT r.timestamp) > 1
        ORDER BY a.id DESC
    """, (lot, day),
    ).fetchall()

    connection.close()

    return [dict(row) for row in rows]

### just for testing - init_db will be called in app.py
def main():
    config = load_config()
    init_db(config["db_path"])
    print(f"Connected succesfuly to {config['db_path']}")
    print("Database ready")

if __name__ == "__main__":
    main()


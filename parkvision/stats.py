# all stats using queries on the database

from parkvision.db import connect_to_db

def occupancy_by_hour(db_path, analysis_id):
    connection = connect_to_db(db_path)

    rows = connection.execute("""
        SELECT strftime('%H', timestamp) AS hour,
               AVG(state = 'occupied') AS occupancy
        FROM spot_detection_results
        WHERE analysis_id = ?
        GROUP BY hour
        ORDER BY hour
    """,
    (analysis_id,)).fetchall()

    connection.close()

    return [dict(row) for row in rows]


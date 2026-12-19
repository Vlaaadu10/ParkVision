# all stats using queries on the database

from parkvision.db import connect_to_db

# Extracts the percentage of occupied parking spots in the parking lot
# hour by hour for the given analysis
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

# Extracts the first no_of_spots most used parking spots in the parking
# for the given analysis + the number of daily visits (useful for
# another stat)
def most_used_spots(db_path, analysis_id, no_of_spots):
    connection = connect_to_db(db_path)

    rows = connection.execute("""
        SELECT spot_id, 
               SUM(minutes) AS total_occupancy,
               COUNT(*) AS visits
        FROM occupancy_periods
        WHERE analysis_id = ?
        GROUP BY spot_id
        ORDER BY total_occupancy DESC LIMIT ?
    """,
    (analysis_id, no_of_spots)).fetchall()

    connection.close()

    return [dict(row) for row in rows]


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

# Computes the average time a car spends in the parking lot
def average_parking_time(db_path, analysis_id):
    connection = connect_to_db(db_path)
    
    row = connection.execute("""
        SELECT AVG(minutes) AS average_parking_time
        FROM occupancy_periods
        WHERE analysis_id = ?
    """,
    (analysis_id,)).fetchone()

    connection.close()

    if row["average_parking_time"] is None:
        return 0
    return row["average_parking_time"]

# Determines the maximum time a car had spent in the parking lot in the given
# analysis and on which parking spot
def max_parking_time(db_path, analysis_id):
    connection = connect_to_db(db_path)
    
    row = connection.execute("""
        SELECT spot_id, minutes, start_time, end_time
        FROM occupancy_periods
        WHERE analysis_id = ?
        ORDER BY minutes DESC LIMIT 1
    """,
    (analysis_id,)).fetchone()

    connection.close()

    if row is None:
        return 0
    return dict(row)
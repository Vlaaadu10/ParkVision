# all stats using queries on the database
from parkvision.db import connect_to_db

DEFAULT_LIMIT = 10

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
def most_used_spots(db_path, analysis_id, no_of_spots=DEFAULT_LIMIT):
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

# Extracts the occupancy per spot for a better visual experience in the GUI
def occupancy_per_spot(db_path, analysis_id):
    connection = connect_to_db(db_path)
    
    rows = connection.execute("""
        SELECT spot_id, SUM(minutes) AS total_minutes
        FROM occupancy_periods
        WHERE analysis_id = ?
        GROUP BY spot_id
    """,
    (analysis_id,)).fetchall()
    
    connection.close()

    minutes_per_spot = {}
    for row in rows:
        minutes_per_spot[row["spot_id"]] = row["total_minutes"]

    return minutes_per_spot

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

# Determines the rush hour in the parking lot = the hour with the greatest
# occupancy
def rush_hour(db_path, analysis_id):
    hourly_occupancy_results = occupancy_by_hour(db_path, analysis_id)

    if not hourly_occupancy_results:
        return None
    return max(hourly_occupancy_results, key= lambda occ:occ["occupancy"])

# Counts the unusned parking spots in the given analysis
def unused_spots(db_path, analysis_id):
    connection = connect_to_db(db_path)
        
    row = connection.execute("""
        SELECT COUNT(DISTINCT spot_id) AS unused
        FROM spot_detection_results
        WHERE analysis_id = ? AND
              spot_id NOT IN (SELECT spot_id 
                              FROM occupancy_periods
                              WHERE analysis_id = ?)
    """,
    (analysis_id, analysis_id)).fetchone()

    connection.close()

    return row["unused"]

# Counts all visits (entries) in the parking lot for a given analysis
def total_visits(db_path, analysis_id):
    connection = connect_to_db(db_path)
            
    row = connection.execute("""
        SELECT COUNT(*) AS visits
        FROM occupancy_periods
        WHERE analysis_id = ?
    """,
    (analysis_id,)).fetchone()

    connection.close()

    return row["visits"]
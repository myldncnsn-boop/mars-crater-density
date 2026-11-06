import duckdb

# Query 1: overall rates per starting radius
q1 = """
SELECT run_id,
       COUNT(*)               AS n,
       AVG(grew::INT)         AS grew_rate,
       AVG(hit_cap::INT)      AS cap_rate,
       AVG(insufficient::INT) AS insuff_rate
FROM 'experiments/run_*.csv'
GROUP BY run_id
ORDER BY run_id
"""

# Query 2: overshoot rate among points that grew (final count above 75)
q2 = """
SELECT run_id,
       COUNT(*)                     AS n_grew,
       AVG((final_count > 75)::INT) AS overshoot_rate
FROM 'experiments/run_*.csv'
WHERE grew
GROUP BY run_id
ORDER BY run_id
"""

# Query 3: circle size per run (what a smaller start buys you)
q3 = """
SELECT run_id,
       AVG(final_radius)    AS mean_final_radius,
       MEDIAN(final_radius) AS median_final_radius,
       AVG(final_count)     AS mean_final_count
FROM 'experiments/run_*.csv'
GROUP BY run_id
ORDER BY run_id
"""

# Query 4: self-join on point_id. Same point, start 60 vs start 100.
# Which points hit the cap from a 60 km start but not from a 100 km start?
q4 = """
SELECT a.point_id,
       a.lat, a.lon,
       a.final_radius AS radius_from_60,
       b.final_radius AS radius_from_100,
       a.final_count  AS count_from_60,
       b.final_count  AS count_from_100
FROM 'experiments/run_60.csv'  AS a
JOIN 'experiments/run_100.csv' AS b ON a.point_id = b.point_id
WHERE a.hit_cap AND NOT b.hit_cap
ORDER BY a.point_id
"""

for title, q in [("Query 1: overall rates", q1),
                 ("Query 2: overshoot rate among points that grew", q2),
                 ("Query 3: circle size per run", q3),
                 ("Query 4: capped at 60 but not at 100", q4)]:
    print(title)
    duckdb.sql(q).show()
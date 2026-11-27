import duckdb

FILES = {
    "OLD TILES": "mars_age_tiles_agg_run2.csv",
    "NEW CIRCLES": "mars_age_circles_agg_adaptive.csv",
}

for label, path in FILES.items():
    query = f"""
    SELECT
      COUNT(*)                                          AS n_regions,
      ROUND(AVG(N), 1)                                  AS mean_count,
      ROUND(STDDEV(N), 1)                               AS sd_count,
      QUANTILE_CONT(N, 0.5)                             AS median_count,
      ROUND(AVG(CASE WHEN N < 50 THEN 1 ELSE 0 END), 3) AS frac_under_50
    FROM read_csv_auto('{path}')
    """
    print(label)
    print(duckdb.sql(query))

for label, path in FILES.items():
    print(label, "- relative age uncertainty")
    print(duckdb.sql(f"""
    SELECT
      ROUND(100 * QUANTILE_CONT((("Age+" - "Age-") / 2) / Age, 0.5), 2) AS median_pct,
      ROUND(100 * QUANTILE_CONT((("Age+" - "Age-") / 2) / Age, 0.9), 2) AS p90_pct
    FROM read_csv_auto('{path}')
    WHERE Age > 0
    """))
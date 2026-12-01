# =============================================================================
# 03_build_panel.R
# Build the firm x month early-warning panel from the Parquet files.
# All heavy work (joins, aggregation, rolling windows over millions of rows)
# runs inside DuckDB; only the final panel is written to disk.
# Output: data/agg/firm_month_panel.parquet
# =============================================================================

source("code/00_config.R")
source("code/utils.R")
load_packages(c("DBI", "duckdb"))

con <- connect_duckdb()
# NOTE: do not use on.exit() here. These scripts are run with source(), and at
# the top level of a sourced file on.exit() fires as soon as that expression is
# evaluated, closing the connection immediately ("Invalid connection" later).
# Inside a function (see load_panel in utils.R) on.exit is fine.
# the 'complaints' view from 02_ingest_parquet.R lives in the DuckDB file
stopifnot("Run 02_ingest_parquet.R first." =
            "complaints" %in% DBI::dbListTables(con))

run_sql_file(con, file.path(DIR_SQL, "02_firm_month_panel.sql"),
             c(list(PANEL_PARQUET = PANEL_PARQUET), PARAMS))

# --- Check: the firm x month grid has no missing calendar months ---------------
# The rolling windows use ROWS BETWEEN; that equals calendar months only because
# step 7 of the SQL builds a dense grid (every firm, every month, zeros filled).
# This makes the assumption explicit and stops the run if it ever breaks.
gaps <- DBI::dbGetQuery(con, "
  SELECT COUNT(*) AS firms_with_gaps FROM (
    SELECT company, COUNT(*) AS n, MIN(month) AS a, MAX(month) AS b
    FROM dense GROUP BY company)
  WHERE n <> date_diff('month', a, b) + 1;")$firms_with_gaps
stopifnot("Firm-month grid has missing months; rolling windows would be wrong." = gaps == 0)
message("Grid check: every firm has every calendar month between its first and last month.")

# --- Panel summary -------------------------------------------------------------
smry <- DBI::dbGetQuery(con, sprintf("
  SELECT COUNT(*)                                   AS rows,
         COUNT(DISTINCT company)                    AS firms,
         MIN(month)                                 AS first_month,
         MAX(month)                                 AS last_month,
         SUM(CASE WHEN has_outcome THEN 1 ELSE 0 END) AS rows_with_outcome,
         AVG(deteriorate)                           AS event_rate
  FROM read_parquet('%s');", PANEL_PARQUET))
print(smry)
write.csv(smry, file.path(DIR_TAB, "panel_summary.csv"), row.names = FALSE)

events_by_year <- DBI::dbGetQuery(con, sprintf("
  SELECT year, COUNT(*) AS firm_months, SUM(deteriorate) AS events,
         AVG(deteriorate) AS event_rate, AVG(late_past12) AS mean_late_rate
  FROM read_parquet('%s') WHERE has_outcome
  GROUP BY year ORDER BY year;", PANEL_PARQUET))
print(events_by_year)
write.csv(events_by_year, file.path(DIR_TAB, "panel_events_by_year.csv"), row.names = FALSE)

DBI::dbDisconnect(con, shutdown = TRUE)

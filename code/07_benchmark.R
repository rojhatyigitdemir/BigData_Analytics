# =============================================================================
# 07_benchmark.R : SQLite vs DuckDB/Parquet on the CFPB complaints CSV
# Author: Massoud Saleh. Run from the project root, after the raw CSV exists.
# Not part of run_all.R: the SQLite load takes a long time on the full file.
#   Rscript code/07_benchmark.R
# Extra packages: RSQLite, readr, bench
# Set SAMPLE_ROWS to a number (e.g. 1e6) for a quick test run.
# =============================================================================
source("code/00_config.R")
suppressPackageStartupMessages({ library(DBI); library(data.table); library(ggplot2) })

SAMPLE_ROWS <- NA        # test run; NA = full 5.9 GB file
CSV   <- RAW_CSV           # honours CFPB_CSV, see 00_config.R
DIR_B <- "data/bench"
dir.create(DIR_B, showWarnings = FALSE, recursive = TRUE)
dir.create("output/tables",  showWarnings = FALSE, recursive = TRUE)
dir.create("output/figures", showWarnings = FALSE, recursive = TRUE)

if (!is.na(SAMPLE_ROWS)) {
  src <- file.path(DIR_B, "sample.csv")
  fwrite(fread(CSV, nrows = SAMPLE_ROWS), src)
  tag <- "sample"
} else {
  src <- CSV
  tag <- "full"
}
sqlite_file <- file.path(DIR_B, paste0("bench_", tag, ".sqlite"))
duck_pq     <- file.path(DIR_B, paste0("bench_", tag, ".parquet"))
unlink(c(sqlite_file, duck_pq))

LATE <- "CASE WHEN \"Timely response?\" = 'No' THEN 1 ELSE 0 END"

## ---- 1. LOAD: SQLite (CSV -> .sqlite) -------------------------------------
message("Loading SQLite ...")
con_s <- dbConnect(RSQLite::SQLite(), sqlite_file)
t_sqlite_load <- system.time({
  readr::read_csv_chunked(
    src,
    callback = readr::SideEffectChunkCallback$new(function(chunk, pos) {
      dbWriteTable(con_s, "complaints", as.data.frame(chunk), append = TRUE)
    }),
    chunk_size = 500000,
    col_types = readr::cols(.default = readr::col_character()),
    progress = FALSE
  )
})[["elapsed"]]
message(sprintf("  SQLite load: %.1f s", t_sqlite_load))

## date format check (SQLite stores the date as text)
d1 <- dbGetQuery(con_s, "SELECT \"Date received\" AS d FROM complaints LIMIT 1")$d
month_sqlite <- if (grepl("/", d1)) {
  "substr(\"Date received\",7,4) || '-' || substr(\"Date received\",1,2)"
} else {
  "substr(\"Date received\",1,7)"
}
message("  first date value: ", d1)

## ---- 2. LOAD: DuckDB (CSV -> Parquet) -------------------------------------
message("Loading DuckDB/Parquet ...")
con_d <- dbConnect(duckdb::duckdb())
t_duck_load <- system.time({
  dbExecute(con_d, sprintf(
    "COPY (SELECT * FROM read_csv('%s', header = true, sample_size = -1))
     TO '%s' (FORMAT PARQUET)", src, duck_pq))
})[["elapsed"]]
message(sprintf("  DuckDB load: %.1f s", t_duck_load))

## ---- 3. The three questions -----------------------------------------------
q_s <- list(
  count      = "SELECT COUNT(*) AS n FROM complaints",
  by_company = sprintf("SELECT \"Company\" AS company, COUNT(*) AS n, SUM(%s) AS late
                        FROM complaints GROUP BY \"Company\"", LATE),
  by_month   = sprintf("SELECT %s AS month, COUNT(*) AS n, SUM(%s) AS late
                        FROM complaints GROUP BY 1", month_sqlite, LATE)
)
pq <- sprintf("read_parquet('%s')", duck_pq)
q_d <- list(
  count      = sprintf("SELECT COUNT(*) AS n FROM %s", pq),
  by_company = sprintf("SELECT \"Company\" AS company, COUNT(*) AS n, SUM(%s) AS late
                        FROM %s GROUP BY \"Company\"", LATE, pq),
  by_month   = sprintf("SELECT strftime(\"Date received\", '%%Y-%%m') AS month,
                        COUNT(*) AS n, SUM(%s) AS late FROM %s GROUP BY 1", LATE, pq)
)

## ---- 4. Fairness check: same answers? -------------------------------------
message("Fairness check ...")
chk <- rbindlist(lapply(names(q_s), function(k) {
  a <- as.data.table(dbGetQuery(con_s, q_s[[k]]))
  b <- as.data.table(dbGetQuery(con_d, q_d[[k]]))
  data.table(query = k,
             rows_sqlite = nrow(a), rows_duckdb = nrow(b),
             sum_n_sqlite = sum(a$n), sum_n_duckdb = sum(b$n),
             sum_late_sqlite = if ("late" %in% names(a)) sum(a$late) else NA_real_,
             sum_late_duckdb = if ("late" %in% names(b)) sum(b$late) else NA_real_)
}))
print(chk)
fwrite(chk, "output/tables/benchmark_fairness.csv")

## ---- 5. Timing ------------------------------------------------------------
res <- list()
add <- function(engine, query, fn) {
  message(sprintf("  timing %s / %s", engine, query))
  b <- bench::mark(fn(), iterations = 5, check = FALSE, memory = FALSE)
  res[[length(res) + 1]] <<- data.table(engine = engine, query = query,
                                        median_s = as.numeric(b$median),
                                        min_s = as.numeric(b$min))
}
message("Timing queries ...")
for (k in names(q_s)) add("SQLite (no index)", k, function() dbGetQuery(con_s, q_s[[k]]))
size_sqlite_noindex <- file.size(sqlite_file)

t_index <- system.time(
  dbExecute(con_s, "CREATE INDEX idx_company ON complaints(\"Company\", \"Timely response?\")")
)[["elapsed"]]
message(sprintf("  index build: %.1f s", t_index))
for (k in names(q_s)) add("SQLite (with index)", k, function() dbGetQuery(con_s, q_s[[k]]))
for (k in names(q_d)) add("DuckDB (Parquet)", k, function() dbGetQuery(con_d, q_d[[k]]))

bm <- rbindlist(res)
fwrite(bm, paste0("output/tables/benchmark_", tag, ".csv"))

## ---- 6. Load times and file sizes -----------------------------------------
load_tab <- data.table(
  item = c("SQLite load from CSV (s)", "SQLite index build (s)", "DuckDB CSV->Parquet (s)",
           "CSV (GB)", "SQLite file, no index (GB)", "SQLite file, with index (GB)",
           "Parquet file (GB)"),
  value = c(t_sqlite_load, t_index, t_duck_load,
            file.size(src) / 1e9, size_sqlite_noindex / 1e9,
            file.size(sqlite_file) / 1e9, file.size(duck_pq) / 1e9))
print(load_tab)
fwrite(load_tab, paste0("output/tables/benchmark_load_", tag, ".csv"))

## ---- 7. Chart and headline ------------------------------------------------
bm[, query := factor(query, levels = c("count", "by_company", "by_month"),
                     labels = c("Count rows", "Late share per company", "Late share per month"))]
bm[, engine := factor(engine, levels = c("SQLite (no index)", "SQLite (with index)", "DuckDB (Parquet)"))]
p <- ggplot(bm, aes(query, median_s, fill = engine)) +
  geom_col(position = position_dodge(width = 0.8), width = 0.7) +
  scale_y_log10() +
  scale_fill_manual(values = c("#BDBDBD", "#7F7F7F", "#2C7FB8")) +
  labs(x = NULL, y = "Median query time (seconds, log scale)", fill = NULL,
       title = paste0("SQLite vs DuckDB on the CFPB complaints (", tag, ")")) +
  theme_minimal(base_size = 12) + theme(legend.position = "bottom")
ggsave(paste0("output/figures/fig5_benchmark_", tag, ".png"), p, width = 8, height = 4.5, dpi = 150)

w <- dcast(bm, query ~ engine, value.var = "median_s")
w[, speedup_vs_noindex := `SQLite (no index)` / `DuckDB (Parquet)`]
print(w)
cat(sprintf("\nHEADLINE: DuckDB answers the company query %.1fx faster than SQLite (no index). Loading: SQLite %.0f s vs DuckDB %.0f s.\n",
            w[query == "Late share per company", speedup_vs_noindex], t_sqlite_load, t_duck_load))

dbDisconnect(con_s)
dbDisconnect(con_d, shutdown = TRUE)

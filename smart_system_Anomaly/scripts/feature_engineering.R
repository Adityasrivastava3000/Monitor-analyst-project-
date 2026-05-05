library(data.table)

data <- fread("data/mac_live_logs_pro.csv")

data[, timestamp := as.POSIXct(
  timestamp,
  format = "%Y-%m-%d %H:%M:%S"
)]

setorder(data, timestamp)

data <- unique(
  data,
  by = "timestamp"
)

data[, cpu_pressure := round(
  cpu_total / 100,
  4
)]

data[, mem_pressure := round(
  mem_used_percent / 100,
  4
)]

data[, process_density := round(
  process_count / max(process_count),
  4
)]

data[, load_pressure := round(
  load_avg / max(load_avg),
  4
)]

data[, health_risk_score := round(
  (
    cpu_pressure +
      mem_pressure +
      load_pressure
  ) / 3,
  4
)]

data[, cpu_moving_avg := round(
  frollmean(
    cpu_total,
    n = 5,
    align = "right",
    fill = NA
  ),
  2
)]

data[, mem_moving_avg := round(
  frollmean(
    mem_used_mb,
    n = 5,
    align = "right",
    fill = NA
  ),
  2
)]

data[, load_moving_avg := round(
  frollmean(
    load_avg,
    n = 5,
    align = "right",
    fill = NA
  ),
  2
)]

data[, cpu_spike := ifelse(
  cpu_total > 80,
  1,
  0
)]

data[, memory_spike := ifelse(
  mem_used_percent > 85,
  1,
  0
)]

data[, load_spike := ifelse(
  load_avg > 5,
  1,
  0
)]

data[, anomaly_signal := ifelse(
  (
    cpu_spike +
      memory_spike +
      load_spike
  ) >= 2,
  1,
  0
)]

data <- na.omit(data)

fwrite(
  data,
  "data/features.csv"
)

cat("\n==============================\n")

cat(
  "Feature Engineering Complete\n"
)

cat(
  "Rows Processed :",
  nrow(data),
  "\n"
)

cat(
  "Columns Created :",
  ncol(data),
  "\n"
)

cat(
  "Output File : data/features.csv\n"
)

cat("==============================\n")
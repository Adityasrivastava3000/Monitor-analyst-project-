library(data.table)
library(isotree)

data <- fread("data/features.csv")

feature_columns <- c(
  "cpu_total",
  "mem_used_percent",
  "mem_used_mb",
  "load_avg",
  "process_count",
  "cpu_pressure",
  "mem_pressure",
  "process_density",
  "load_pressure",
  "health_risk_score",
  "cpu_moving_avg",
  "mem_moving_avg",
  "load_moving_avg"
)

model_data <- data[, ..feature_columns]

model_data <- na.omit(model_data)

iso_model <- isolation.forest(
  model_data,
  ntrees = 100,
  sample_size = 256
)

anomaly_scores <- predict(
  iso_model,
  model_data,
  type = "score"
)

data <- data[1:length(anomaly_scores)]

data[, anomaly_score := round(
  anomaly_scores,
  4
)]

threshold <- quantile(
  data$anomaly_score,
  0.95
)

data[, anomaly := ifelse(
  anomaly_score > threshold,
  1,
  0
)]

fwrite(
  data,
  "data/anomaly_results.csv"
)

cat("\n==============================\n")

cat(
  "Anomaly Detection Complete\n"
)

cat(
  "Rows Processed :",
  nrow(data),
  "\n"
)

cat(
  "Anomalies Found :",
  sum(data$anomaly),
  "\n"
)

cat(
  "Output File : data/anomaly_results.csv\n"
)

cat("==============================\n")
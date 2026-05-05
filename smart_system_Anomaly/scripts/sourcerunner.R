source("scripts/metrics_pro.R")

output_file <- "data/mac_live_logs_pro.csv"

if(!file.exists(output_file)){
  
  write.table(
    data.frame(
      timestamp=character(),
      cpu_user=numeric(),
      cpu_sys=numeric(),
      cpu_idle=numeric(),
      cpu_total=numeric(),
      mem_used_mb=numeric(),
      mem_free_mb=numeric(),
      load_avg=numeric(),
      process_count=numeric()
    ),
    output_file,
    sep=",",
    row.names=FALSE,
    col.names=TRUE
  )
}

while(TRUE){
  
  cpu <- get_cpu_metrics()
  mem <- get_memory_metrics()
  
  row <- data.frame(
    timestamp=format(Sys.time(),"%Y-%m-%d %H:%M:%S"),
    cpu_user=cpu$cpu_user,
    cpu_sys=cpu$cpu_sys,
    cpu_idle=cpu$cpu_idle,
    cpu_total=cpu$cpu_total,
    mem_used_mb=mem$mem_used_mb,
    mem_free_mb=mem$mem_free_mb,
    load_avg=get_load_average(),
    process_count=get_process_count()
  )
  
  write.table(
    row,
    output_file,
    sep=",",
    row.names=FALSE,
    col.names=FALSE,
    append=TRUE
  )
  
  Sys.sleep(5)
  
}
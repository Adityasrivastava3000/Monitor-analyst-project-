library(data.table)

get_cpu_metrics <- function() {
  
  cpu_line <- system(
    "top -l 1 | grep 'CPU usage'",
    intern = TRUE
  )
  
  values <- regmatches(
    cpu_line,
    gregexpr("[0-9.]+", cpu_line)
  )[[1]]
  
  cpu_user <- as.numeric(values[1])
  cpu_sys  <- as.numeric(values[2])
  cpu_idle <- as.numeric(values[3])
  
  cpu_total <- cpu_user + cpu_sys
  
  list(
    cpu_user  = round(cpu_user, 2),
    cpu_sys   = round(cpu_sys, 2),
    cpu_idle  = round(cpu_idle, 2),
    cpu_total = round(cpu_total, 2)
  )
}



get_memory_metrics <- function() {
  
  vm <- system(
    "vm_stat",
    intern = TRUE
  )
  
  page_size <- as.numeric(
    gsub(
      ".*page size of ([0-9]+) bytes.*",
      "\\1",
      vm[1]
    )
  )
  
  get_pages <- function(keyword) {
    
    line <- vm[grep(keyword, vm)]
    
    if(length(line) == 0) return(0)
    
    as.numeric(gsub("[^0-9]", "", line))
    
  }
  
  free_pages <- get_pages("Pages free")
  active     <- get_pages("Pages active")
  inactive   <- get_pages("Pages inactive")
  wired      <- get_pages("Pages wired down")
  compressed <- get_pages("Pages occupied by compressor")
  
  used_memory <- (
    active +
      inactive +
      wired +
      compressed
  ) * page_size / (1024^2)
  
  free_memory <- free_pages * page_size / (1024^2)
  
  total_memory <- used_memory + free_memory
  
  mem_used_percent <- (used_memory / total_memory) * 100
  
  list(
    mem_used_mb = round(used_memory, 2),
    mem_free_mb = round(free_memory, 2),
    mem_used_percent = round(mem_used_percent, 2)
  )
}



get_load_average <- function() {
  
  load <- system(
    "sysctl -n vm.loadavg",
    intern = TRUE
  )
  
  numbers <- regmatches(
    load,
    gregexpr("[0-9.]+", load)
  )[[1]]
  
  if(length(numbers) > 0) {
    return(round(as.numeric(numbers[1]), 2))
  } else {
    return(NA)
  }
  
}



get_process_count <- function() {
  
  as.numeric(
    system(
      "ps -A | wc -l",
      intern = TRUE
    )
  )
  
}



dir.create("data", showWarnings = FALSE)

file_path <- "data/mac_live_logs_pro.csv"



repeat {
  
  cpu <- get_cpu_metrics()
  
  mem <- get_memory_metrics()
  
  load_avg <- get_load_average()
  
  process_count <- get_process_count()
  
  
  
  cpu_health_score <- round(
    1 - (cpu$cpu_total / 100),
    4
  )
  
  mem_health_score <- round(
    1 - (mem$mem_used_percent / 100),
    4
  )
  
  overall_health_score <- round(
    (
      cpu_health_score +
        mem_health_score
    ) / 2,
    4
  )
  
  
  
  new_row <- data.table(
    
    timestamp = format(
      Sys.time(),
      "%Y-%m-%d %H:%M:%S"
    ),
    
    cpu_total = cpu$cpu_total,
    
    cpu_user = cpu$cpu_user,
    
    cpu_idle = cpu$cpu_idle,
    
    mem_used_percent = mem$mem_used_percent,
    
    mem_used_mb = mem$mem_used_mb,
    
    load_avg = load_avg,
    
    process_count = process_count,
    
    cpu_health_score = cpu_health_score,
    
    mem_health_score = mem_health_score,
    
    overall_health_score = overall_health_score
    
  )
  
  
  
  if(file.exists(file_path)) {
    
    old_data <- fread(file_path)
    
    combined <- rbind(
      old_data,
      new_row,
      fill = TRUE
    )
    
  } else {
    
    combined <- new_row
    
  }
  
  
  
  combined[, timestamp := as.POSIXct(
    timestamp,
    format = "%Y-%m-%d %H:%M:%S"
  )]
  
  
  
  setorder(combined, timestamp)
  
  
  
  combined <- unique(
    combined,
    by = "timestamp"
  )
  
  
  
  combined <- tail(combined, 1000)
  
  
  
  fwrite(combined, file_path)
  
  
  
  cat("\n==============================\n")
  
  cat(
    "Timestamp :",
    as.character(new_row$timestamp),
    "\n"
  )
  
  cat(
    "CPU Total :",
    new_row$cpu_total,
    "%\n"
  )
  
  cat(
    "Memory Used :",
    new_row$mem_used_mb,
    "MB\n"
  )
  
  cat(
    "Load Average :",
    new_row$load_avg,
    "\n"
  )
  
  cat(
    "Processes :",
    new_row$process_count,
    "\n"
  )
  
  cat(
    "Overall Health :",
    new_row$overall_health_score,
    "\n"
  )
  
  cat("==============================\n")
  
  
  
  Sys.sleep(5)
  
}
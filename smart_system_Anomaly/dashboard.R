library(shiny)
library(ggplot2)
library(data.table)

data_file <- "data/mac_live_logs_pro.csv"

ui <- fluidPage(
  
  titlePanel("System Monitoring Dashboard"),
  
  fluidRow(
    
    column(
      3,
      wellPanel(
        h4("CPU Usage (%)"),
        h2(textOutput("cpu_value")),
        textOutput("cpu_status")
      )
    ),
    
    column(
      3,
      wellPanel(
        h4("Memory Used (MB)"),
        h2(textOutput("mem_value"))
      )
    ),
    
    column(
      3,
      wellPanel(
        h4("Load Average"),
        h2(textOutput("load_value")),
        textOutput("load_status")
      )
    ),
    
    column(
      3,
      wellPanel(
        h4("Running Processes"),
        h2(textOutput("process_value"))
      )
    )
    
  ),
  
  hr(),
  
  fluidRow(
    column(12, plotOutput("cpu_plot"))
  ),
  
  fluidRow(
    column(12, plotOutput("memory_plot"))
  ),
  
  fluidRow(
    column(12, plotOutput("load_plot"))
  )
  
)

server <- function(input, output, session) {
  
  get_data <- reactive({
    
    invalidateLater(5000, session)
    
    data <- fread(data_file)
    
    tail(data, 200)
    
  })
  
  output$cpu_value <- renderText({
    
    df <- get_data()
    
    round(tail(df$cpu_total,1),2)
    
  })
  
  output$mem_value <- renderText({
    
    df <- get_data()
    
    round(tail(df$mem_used_mb,1),2)
    
  })
  
  output$load_value <- renderText({
    
    df <- get_data()
    
    round(tail(df$load_avg,1),2)
    
  })
  
  output$process_value <- renderText({
    
    df <- get_data()
    
    tail(df$process_count,1)
    
  })
  
  output$cpu_status <- renderText({
    
    df <- get_data()
    
    cpu <- tail(df$cpu_total,1)
    
    if(cpu < 50) {
      "Status: Normal"
    } else if(cpu < 80) {
      "Status: High Load"
    } else {
      "Status: Critical"
    }
    
  })
  
  output$load_status <- renderText({
    
    df <- get_data()
    
    load <- tail(df$load_avg,1)
    
    if(load < 2) {
      "Status: Normal"
    } else if(load < 4) {
      "Status: Moderate Load"
    } else {
      "Status: High System Load"
    }
    
  })
  
  output$cpu_plot <- renderPlot({
    
    df <- get_data()
    
    ggplot(df, aes(x=as.POSIXct(timestamp), y=cpu_total)) +
      geom_line(color="red") +
      labs(title="CPU Usage Over Time", x="Time", y="CPU %")
    
  })
  
  output$memory_plot <- renderPlot({
    
    df <- get_data()
    
    ggplot(df, aes(x=as.POSIXct(timestamp), y=mem_used_mb)) +
      geom_line(color="blue") +
      labs(title="Memory Usage Over Time", x="Time", y="Memory (MB)")
    
  })
  
  output$load_plot <- renderPlot({
    
    df <- get_data()
    
    ggplot(df, aes(x=as.POSIXct(timestamp), y=load_avg)) +
      geom_line(color="green") +
      labs(title="System Load Average", x="Time", y="Load")
    
  })
  
}

shinyApp(ui = ui, server = server)
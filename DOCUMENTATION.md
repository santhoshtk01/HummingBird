## Reading the performance metrics
### CPU Utilization Percentage
    - Using the psutil.cpu_percent() with 5.0 seconds interval.
### Memory Usage Percentage
    - Using the psutil.virtual_memory()
    - The usage percentge is calculated as ((total - available) / total) * 100

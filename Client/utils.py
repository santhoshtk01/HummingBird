from typing import Tuple
import random

def read_perf_metrics() -> Tuple[int, float, float, float, float, float, float]:
    cpu_util_percent = random.randint(0, 100)
    mem_util_percent = random.randint(0, 100)
    disk_read_percent = random.randint(0, 100)
    disk_write_percent = random.randint(0, 100)
    net_upload_percent = random.randint(0, 100)
    net_download_percent = random.randint(0, 100)

    return (
        68,
        cpu_util_percent,
        mem_util_percent,
        disk_read_percent,
        disk_write_percent,
        net_upload_percent,
        net_download_percent
    )

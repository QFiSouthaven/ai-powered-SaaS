# Mock psutil module for testing
import time

def cpu_percent(interval=None):
    return 45.2

def virtual_memory():
    return type('Memory', (), {
        'total': 16 * 1024 * 1024 * 1024,  # 16GB
        'available': 8 * 1024 * 1024 * 1024,  # 8GB
        'percent': 50.0,
        'used': 8 * 1024 * 1024 * 1024  # 8GB
    })()

def disk_usage(path):
    return type('DiskUsage', (), {
        'total': 500 * 1024 * 1024 * 1024,  # 500GB
        'used': 250 * 1024 * 1024 * 1024,   # 250GB
        'free': 250 * 1024 * 1024 * 1024    # 250GB
    })()

def net_io_counters():
    return type('NetIO', (), {
        'bytes_sent': 1024 * 1024 * 100,     # 100MB
        'bytes_recv': 1024 * 1024 * 200,     # 200MB
        'packets_sent': 1000,
        'packets_recv': 2000
    })()

def boot_time():
    return time.time() - 3600  # 1 hour ago

def pids():
    return [1, 2, 3, 4, 5]  # Mock process IDs
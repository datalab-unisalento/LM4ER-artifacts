import time
import json
import psutil
import os
import signal
import sys

def get_cpu_temp():
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            return int(f.read().strip()) / 1000.0
    except:
        try:
            result = subprocess.run(['vcgencmd', 'measure_temp'], capture_output=True, text=True)
            return float(result.stdout.replace('temp=', '').replace("'C", ''))
        except:
            return None

def monitor(output_file, interval=5):
    pid = None
    for arg in sys.argv:
        if arg.startswith('--pid='):
            pid = int(arg.split('=')[1])
    
    metrics = []
    try:
        while True:
            if pid and not psutil.pid_exists(pid):
                break
            
            mem = psutil.virtual_memory()
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_freq = psutil.cpu_freq()
            temp = get_cpu_temp()
            
            process_info = {}
            if pid:
                try:
                    p = psutil.Process(pid)
                    proc_mem = p.memory_info()
                    proc_cpu = p.cpu_percent(interval=0)
                    process_info = {
                        'memory_rss_mb': proc_mem.rss / 1024 / 1024,
                        'cpu_percent': proc_cpu,
                    }
                except:
                    pass
            
            entry = {
                'timestamp': time.time(),
                'cpu_percent_total': cpu_percent,
                'cpu_freq_mhz': cpu_freq.current if cpu_freq else None,
                'memory_total_gb': mem.total / 1024**3,
                'memory_used_gb': mem.used / 1024**3,
                'memory_available_gb': mem.available / 1024**3,
                'temperature_c': temp,
                'process': process_info
            }
            metrics.append(entry)
            
            time.sleep(interval)
    except KeyboardInterrupt:
        pass
    finally:
        with open(output_file, 'w') as f:
            json.dump(metrics, f, indent=2)
        print(f"Saved {len(metrics)} monitoring samples to {output_file}")

if __name__ == '__main__':
    import sys
    output_file = sys.argv[1] if len(sys.argv) > 1 else 'system_metrics.json'
    interval = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    pid = None
    for arg in sys.argv:
        if arg.startswith('--pid='):
            pid = int(arg.split('=')[1])
    monitor(output_file, interval)

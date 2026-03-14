import time
from datetime import datetime

def current_timestamp():
    return int(time.time())

def format_duration(seconds):
    mins, secs = divmod(seconds, 60)
    return f"{int(mins):02d}:{int(secs):02d}"

def timestamp_to_str(ts):
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')
import datetime
from datetime import datetime, date, time, timedelta, timezone

now = datetime.now()

print(now)

dt = datetime(2025, 10, 1, 5, 0, 2, 1)
print(dt)

mydate = date(2025, 10, 1)
mytime = time(23, 50, 50, 50)

print(f"Date: {mydate}")
print(f"Time: {mytime}")

print(f"年: {dt.year}")
print(f"月: {dt.month}")
print(f"日: {dt.day}")
print(f"小时: {dt.hour}")
print(f"星期几 (Mon=0, Sun=6): {dt.weekday()}")

delta = timedelta(days=7, hours=5)
print(f"时间差: {delta}")

future_dt = dt + delta

past_dt = dt - delta

print(f"现在: {dt}")
print(f"未来: {future_dt}")

diff = future_dt - dt
print(f"时间差: {diff}")


formatted_str = dt.strftime("%Y-%m-%d %H:%M:%S")
print(f"格式化字符串: {formatted_str}")

date_str = "2025-11-20 09:15:00"
dt_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
print(f"解析后的 datetime 对象: {dt_obj}")

import pytz

shanghai_tz = pytz.timezone('Asia/Shanghai')
shanghai_now = datetime.now(shanghai_tz)
print(f"上海当前时间: {shanghai_now}")

naive_dt = datetime(2025, 10, 13, 10, 0, 0)
aware_dt = shanghai_tz.localize(naive_dt)
print(f"指定时区的时间: {aware_dt}")

london_tz = pytz.timezone('Europe/London')
london_dt = datetime.now(london_tz) 
print(f"伦敦时间: {london_dt}")

new_york_tz = pytz.timezone('America/New_York')

new_york_dt = london_dt.astimezone(new_york_tz)
print(f"转换到纽约时间: {new_york_dt}")

utc_tz = pytz.utc
utc_dt = london_dt.astimezone(utc_tz)
print(f"转换到 UTC 时间: {utc_dt}")

ts = dt.timestamp()
print(f"时间戳 (秒): {ts}")

import time
ts = time.time()

dt_from_ts = datetime.fromtimestamp(ts)
print(f"从时间戳创建的本地时间: {dt_from_ts}")

dt_from_utc_ts = datetime.fromtimestamp(ts, timezone.utc) 
print(f"从时间戳创建的 UTC 时间: {dt_from_utc_ts}")
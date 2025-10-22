# Datetime 库
datetime 是 Python 中用于处理 时间(time) 和 日期(date) 的标准库.

## 1.datetime 库中的核心类
datetime 库中定义了几个主要的类，它们在不同的粒度上表示时间信息：
### date: 
表示一个理想化的日期（年、月、日），假设当前的公历已在过去和未来无限期地有效。它没有时间概念。

属性: $\text{year}$、$\text{month}$、$\text{day}$

### time: 
表示一天中的时间（小时、分钟、秒、微秒），独立于任何特定的日期。

属性: $\text{hour}$、$\text{minute}$、$\text{second}$、$\text{microsecond}$、$\text{tzinfo}$（时区信息）
### datetime: 
是 $\text{date}$ 和 $\text{time}$ 的组合，表示一个特定的日期和时间。这是最常用的类。

属性: 包含 $\text{date}$ 和 $\text{time}$ 的所有属性。

### timedelta: 
表示两个 $\text{date}$、$\text{time}$ 或 $\text{datetime}$ 实例之间的时间差（持续时间）。

属性: $\text{days}$、$\text{seconds}$、$\text{microseconds}$

### tzinfo: 
是一个抽象基类，用于表示时区信息。

## 2.常用操作

### 1.创建 datetime 对象
当前日期和时间:
```Python
from datetime import datetime
now = datetime.now() 
# 或者 
# now = datetime.today() 
print(now)
```
```bash
2025-10-22 23:47:03.673243
```
指定日期和时间:
```Python
from datetime import datetime
dt = datetime(2025, 10, 1, 5, 0, 2, 1) # 年, 月, 日, 小时, 分钟, 秒
print(dt)
```
```bash
2025-10-01 05:00:02.000001
```
创建 date 或 time 对象:
```Python
from datetime import date, time
d = date(2025, 10, 1)
t = time(23, 50, 50, 50)
print(f"Date: {d}")
print(f"Time: {t}")
```
```bash
Date: 2025-10-01
Time: 23:50:50.000050
```
### 2.获取对象
可以使用属性直接访问 $\text{datetime}$ 对象的各个组成部分：
```Python
from datetime import datetime
dt = datetime.now()
print(f"年: {dt.year}")
print(f"月: {dt.month}")
print(f"日: {dt.day}")
print(f"小时: {dt.hour}")
print(f"星期几 (Mon=0, Sun=6): {dt.weekday()}")
```
```bash
年: 2025
月: 10
日: 1
小时: 5
星期几 (Mon=0, Sun=6): 2
```
### 3.日期和时间的加减
$\text{timedelta}$ 对象可以用来计算时间差或进行日期时间的偏移。
```Python
from datetime import datetime, timedelta

# 创建一个 timedelta 对象
delta = timedelta(days=7, hours=5)
print(f"时间差: {delta}")

dt = datetime.now()
# 7天5小时之后
future_dt = dt + delta
# 7天5小时之前
past_dt = dt - delta

print(f"现在: {dt}")
print(f"未来: {future_dt}")

# 两个 datetime 对象相减，结果是 timedelta
diff = future_dt - dt
print(f"时间差: {diff}")
```
```bash
时间差: 7 days, 5:00:00
现在: 2025-10-01 05:00:02.000001
未来: 2025-10-08 10:00:02.000001
时间差: 7 days, 5:00:00
```
### 4.格式化和解析
格式化 (datetime 转字符串): 使用 $\text{strftime()}$ 方法将 $\text{datetime}$ 对象格式化为指定格式的字符串。

常用的格式代码：

$\text{\%Y}$: 四位数的年份（例如 2025）

$\text{\%m}$: 两位数的月份（01 到 12）

$\text{\%d}$: 两位数的日期（01 到 31）

$\text{\%H}$: 24小时制的小时（00 到 23）

$\text{\%M}$: 分钟（00 到 59）

$\text{\%S}$: 秒（00 到 59）

$\text{\%a}$: 星期几的简称（例如 Mon）

$\text{\%A}$: 星期几的全称（例如 Monday）
```Python
from datetime import datetime
dt = datetime.now()
formatted_str = dt.strftime("%Y-%m-%d %H:%M:%S")
print(f"格式化字符串: {formatted_str}")
```
```bash
格式化字符串: 2025-10-01 05:00:02
```
解析 (字符串转 datetime): 使用 $\text{strptime()}$ 方法将符合特定格式的字符串解析为 $\text{datetime}$ 对象。
```Python
from datetime import datetime
date_str = "2023-11-20 09:15:00"
# 注意：格式字符串必须与输入字符串完全匹配
dt_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
print(f"解析后的 datetime 对象: {dt_obj}")
```
```bash
解析后的 datetime 对象: 2025-11-20 09:15:00
```

## 5.时区处理

$\text{datetime}$ 对象可以分为两种：

1. Naive (简单/天真) $\text{datetime}$: 不包含任何时区信息的对象。默认情况下，使用 $\text{datetime.now()}$ 创建的就是简单对象。

2. Aware (感知/知晓) $\text{datetime}$: 包含明确时区信息的对象。Python 标准库 $\text{datetime}$ 中自带的 $\text{tzinfo}$ 类通常不足以进行复杂的时区操作，因此通常需要使用第三方库 $\text{pytz}$。

```bash
pip install pytz
```
### 1. 创建一个 Aware $\text{datetime}$ 对象
```Python
from datetime import datetime
import pytz

# 1. 获取目标时区对象 (例如：上海)
shanghai_tz = pytz.timezone('Asia/Shanghai')

# 2. 创建一个感知时区的当前时间
shanghai_now = datetime.now(shanghai_tz)
print(f"上海当前时间: {shanghai_now}")

# 3. 将一个 Naive datetime 对象转换为 Aware 对象
naive_dt = datetime(2025, 10, 13, 10, 0, 0)
aware_dt = shanghai_tz.localize(naive_dt)
print(f"指定时区的时间: {aware_dt}")
```
```bash
上海当前时间: 2025-10-23 00:13:05.534233+08:00
指定时区的时间: 2025-10-13 10:00:00+08:00
```
### 2.时区转换 (Time Zone Conversion)
```Python
from datetime import datetime
import pytz

# 假设我们有一个在伦敦的时间
london_tz = pytz.timezone('Europe/London')
# 创建一个伦敦时间
london_dt = datetime.now(london_tz) 
print(f"伦敦时间: {london_dt}")

# 目标时区：纽约
new_york_tz = pytz.timezone('America/New_York')

# 转换到纽约时间
new_york_dt = london_dt.astimezone(new_york_tz)
print(f"转换到纽约时间: {new_york_dt}")

# 目标时区：UTC (世界协调时间)
utc_tz = pytz.utc
utc_dt = london_dt.astimezone(utc_tz)
print(f"转换到 UTC 时间: {utc_dt}")
```
```bash
伦敦时间: 2025-10-22 17:16:08.577363+01:00
转换到纽约时间: 2025-10-22 12:16:08.577363-04:00
转换到 UTC 时间: 2025-10-22 16:16:08.577363+00:00
```
### 3. $\text{timestamp}$ (时间戳)
```Python
from datetime import datetime
# 对于 Naive 对象，它通常被假定为本地时区
dt = datetime(2025, 10, 13, 10, 0, 0)
ts = dt.timestamp()
print(f"时间戳 (秒): {ts}")
```
```bash
时间戳 (秒): 1759266002.000001
```
```Python
from datetime import datetime, timezone
import time

# 假设有一个时间戳
ts = time.time() # 获取当前时间戳

# 从时间戳创建 datetime 对象
dt_from_ts = datetime.fromtimestamp(ts)
print(f"从时间戳创建的本地时间: {dt_from_ts}")

# 如果要创建 UTC 时间，使用 fromtimestamp(ts, tz=pytz.utc) (需要 pytz) 或 fromutc()
dt_from_utc_ts = datetime.fromtimestamp(ts, timezone.utc)
print(f"从时间戳创建的 UTC 时间: {dt_from_utc_ts}")
```
```bash
从时间戳创建的 UTC 时间: 2025-10-22 16:22:15.227850+00:00
```
## 6.总结
|操作|描述|核心方法/类|备注|
|---|---|---|---|
|创建|获取当前时间或指定时间点。|datetime.now() 或 datetime() 构造函数|datetime.now() 默认为 Naive 对象。
|计算|日期时间的加减运算。|timedelta| datetime 对象可以直接加减 timedelta 对象。
|格式化|datetime 与字符串的互转。|strftime() (转字符串) 和 strptime() (转 datetime)|依赖正确的格式代码，如 %Y、%m、%d 等。
|时区|处理跨时区时间。|timezone (标准库) 或 pytz (第三方库)|推荐使用 datetime.fromtimestamp(ts, timezone.utc)。
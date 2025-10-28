import pandas as pd
import matplotlib.pyplot as plt

# 读取 CSV
filename = r"C:\Users\hh\Desktop\python\Shenzhen.csv"
df = pd.read_csv(filename) #返回DataFrame（带行索引index和列索引columns的二维表格values值）

# 确保有 datetime 列并设为索引
df["datetime"] = pd.to_datetime(df[["Year", "Month", "Day", "Hour"]])
df = df.set_index("datetime") #设置索引为 datetime 列

# 计算不同时间尺度的平均温度
monthly_temps = df["Tdry"].resample("ME").mean()   # 每月平均
daily_temps   = df["Tdry"].resample("D").mean()    # 每日平均
hourly_temps  = df["Tdry"].resample("h").mean()    # 每小时平均

# 绘图函数
def plot_temp(df, start, end):
    """
    根据选择的时间范围自动绘制气温曲线
    - 如果范围 <= 1天：按小时显示
    - 如果范围 <= 2个月：按天显示
    - 否则：按月显示
    """
    subset = df.loc[start:end, "Tdry"]

    fig, ax = plt.subplots()

    days = (pd.to_datetime(end) - pd.to_datetime(start)).days
    if days <= 1:
        subset.resample("h").mean().plot(marker="o")
    elif days <= 62:
        subset.resample("D").mean().plot(marker="o")
    else:
        subset.resample("ME").mean().plot(marker="o")

    ax.set_title(f"Temperature in ShenZhen between{start} and {end}")
    ax.set_ylabel("Temp (°C)")
    plt.show()

plot_temp(df, "2015-01-01", "2015-02-28")
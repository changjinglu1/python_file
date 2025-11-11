import json
import plotly.express as px
import pandas as pd

filenaem = r"C:\Users\hh\Desktop\python\eq_data.json"
with open(filenaem, "r") as f:
    all_eq_data = json.load(f)
    all_eq_dicts = all_eq_data["features"]
    magnitudes, longitudes, latitudes, titles, times = [], [], [], [], []
    for ep_dict in all_eq_dicts:
        magnitude = ep_dict["properties"]["mag"]
        title = ep_dict["properties"]["title"]
        longitude = ep_dict["geometry"]["coordinates"][0]
        latitude = ep_dict["geometry"]["coordinates"][1]
        timestamp = ep_dict["properties"]["time"]
        time = pd.to_datetime(timestamp, unit='ms')
        magnitudes.append(magnitude)
        titles.append(title)
        longitudes.append(longitude)    
        latitudes.append(latitude)
        times.append(time)

data = pd.DataFrame(data=zip(titles, magnitudes, longitudes, latitudes, times), #把四个列表按位置配对，形成一个个元组
                    columns=["Title", "Magnitude", "Longitude", "Latitude", "Time"]) #指定列名

data["Day"] = data["Time"].dt.to_period("D").astype(str) #提取日，转换为字符串格式

fig = px.scatter_geo(data_frame=data,lon="Longitude", lat="Latitude", size="Magnitude",
                     size_max=80,
                     labels={"lon":"经度", "lat":"纬度"},
                     hover_name="Title",
                     hover_data={"Magnitude":True},
                     title="全球地震分布图",
                     color="Magnitude",color_continuous_scale="Blues",
                     animation_frame="Day",
                     )
# 调整点和文字大小
# fig.update_traces(marker=dict(sizemode="area", sizeref=0.05, size=40))
fig.update_layout(hoverlabel=dict(font_size=64))

fig.write_html("global_earthquakes.html")
fig.show()
#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import re
from io import StringIO

file = r"F:\Solar wind data\1903201.txt"

data_rows = []
with open(file, "r") as f:
    for line in f:
        if re.match(r"^\s*20\d{2}\s+\d+\s+\d+\s+\d+", line):
            data_rows.append(line)

buffer = StringIO("".join(data_rows))

df = pd.read_csv(
    buffer,
    sep=r"\s+",
    engine="python",
    header=None,
    names=["YYYY", "DOY", "HR", "MN", "BY", "BZ", "Speed", "Pressure", "AE"]
)

df = df.apply(pd.to_numeric, errors="coerce")

df = df.replace([99999.9, 99.99, 9999.99], np.nan)

df = df.astype(float)

df["datetime"] = (
    pd.to_datetime(df["YYYY"].astype(int), format="%Y")
    + pd.to_timedelta(df["DOY"] - 1, unit="d")
    + pd.to_timedelta(df["HR"], unit="h")
    + pd.to_timedelta(df["MN"], unit="m")
)

df = df.set_index("datetime")

parameters = ['BY', 'BZ', 'Speed', 'Pressure', 'AE']  
labels = ['BY', 'BZ', 'Speed', 'Pressure', 'AE']  
colors = ['purple', 'black', 'blue', 'green', 'red'] 

start_time = df.index.min()
end_time   = df.index.max()

for i, param in enumerate(parameters):
    plt.figure(figsize=(12, 4))
    plt.plot(df.index, df[param], color=colors[i])
    
    unit = 'nT' if param in ['BY' ,'BZ', 'AE'] else 'km/s' if param == 'Speed' else 'nPa'
    plt.ylabel(f"{labels[i]} ({unit})", fontsize=16)
    plt.xlabel("Time", fontsize=16)
    plt.tick_params(axis='both', labelsize=16)
    plt.xlim(start_time, end_time)
    plt.grid(True)
    plt.title(f"{labels[i]} over Time", fontsize=16)
    
    plt.tight_layout()
    plt.show()


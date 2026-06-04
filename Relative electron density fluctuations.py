#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import h5py
import numpy as np
import pandas as pd
from datetime import datetime, timezone
import matplotlib.pyplot as plt

q  = 1.602e-19
me = 9.109e-31
r = 0.00025
l = 0.025
A = 2 * np.pi * r * l
K = q**1.5 / np.pi * np.sqrt(2 / me)

nlp_file = r"F:\current\2018\NorSat-1-POBC-LPR-20180319_01-c.h5f"

with h5py.File(nlp_file, 'r') as f:
    timestamps = f['m-NLP/timestamp'][:]
    currents = [f[f'm-NLP/current{i}'][:] for i in range(1, 5)]
    biases = [f[f'm-NLP/bias{i}'][0] for i in range(1, 5)]

I = np.vstack(currents).T * 1e-6
V = np.array(biases)

t_utc = np.array([
    datetime.fromtimestamp(ts, tz=timezone.utc)
    for ts in timestamps
])

ne_all = np.zeros(I.shape[0])

for i in range(I.shape[0]):
    I2 = I[i]**2
    slope, _ = np.polyfit(V, I2, 1)
    slope = max(slope, 0)
    ne_all[i] = np.sqrt(slope) / (K * A)

t_start = datetime(2018, 3, 19, 1, 32, 0, tzinfo=timezone.utc)
t_end   = datetime(2018, 3, 19, 1, 34, 0, tzinfo=timezone.utc)

mask = (t_utc >= t_start) & (t_utc <= t_end)

t_seg  = t_utc[mask]
ne_seg = ne_all[mask]

dt = np.median(np.diff(timestamps))
ne_series = pd.Series(ne_seg)

windows = {
    10: "lightblue",
    1: "blue",
    0.05: "red"
}

results = {}

for window_sec, color in windows.items():
    window_pts = max(1, int(window_sec / dt))

    
    ne_bg = ne_series.rolling(
        window=window_pts,
        center=True,
        min_periods=1
    ).mean()
    
    delta_ne_norm = (ne_series - ne_bg) / ne_bg

    delta_abs = np.abs(delta_ne_norm) * 100

    results[window_sec] = {
        "data": delta_abs,
        "color": color
    }

    rms_percent = np.sqrt(np.mean(delta_ne_norm**2)) * 100
    print(f"RMS ΔNe/Ne for {window_sec}s window = {rms_percent:.2f}%")

plt.figure(figsize=(12, 6))

for window_sec in [10, 1, 0.05]:
    plt.plot(
        t_seg,
        results[window_sec]["data"],
        color=results[window_sec]["color"],
        linewidth=1.5,
        label=f"{window_sec} s window"
    )

plt.xlabel("Time (UTC)", fontsize=14)
plt.ylabel("|Δne / ne| [%]", fontsize=14)
plt.title("Magnitude of Relative Electron Density Fluctuations", fontsize=14)

plt.tick_params(axis='both', labelsize=14)
plt.grid(alpha=0.3)
plt.legend(fontsize=12)
plt.xlim(t_start, t_end)

plt.show()


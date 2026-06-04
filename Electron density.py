#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import h5py
import numpy as np
from datetime import datetime, timezone
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d

q  = 1.602e-19       
me = 9.109e-31       
r = 0.00025          
l = 0.025            
A = 2 * np.pi * r * l
K = q**1.5 / np.pi * np.sqrt(2 / me)

nlp_file = r"F:\current\2017\NorSat-1-POBC-LPR-20171130_09-c.h5f"

with h5py.File(nlp_file, 'r') as f:
    timestamps = f['m-NLP/timestamp'][:]                  
    currents = [f[f'm-NLP/current{i}'][:] for i in range(1,5)]
    biases = [f[f'm-NLP/bias{i}'][0] for i in range(1,5)]  

I = np.vstack(currents).T * 1e-6  
V = np.array(biases)
t_utc = [datetime.fromtimestamp(ts, tz=timezone.utc) for ts in timestamps]

ne_all = np.empty(I.shape[0])

for t in range(I.shape[0]):
    I2 = I[t]**2
    slope, _ = np.polyfit(V, I2, 1)
    slope = max(slope, 0)                   
    ne_all[t] = np.sqrt(slope) / (K * A)    

orbit_file = r"F:\orbit\2017\November\NorSat-1-orbit-20171130.h5f"

with h5py.File(orbit_file, 'r') as f:
    orbit_timestamps = f['NorSat-1/timestamp'][:]  
    latitude = f['NorSat-1/latitude'][:]           


lat_interp = interp1d(orbit_timestamps, latitude, kind='linear', fill_value='extrapolate')
nlp_latitude = lat_interp(timestamps)


fig, ax1 = plt.subplots(figsize=(12,6))


ax1.plot(t_utc, ne_all, label="Electron density", linewidth=1.5, color="tab:blue")
ax1.set_xlabel("Time (UTC)", fontsize=18)
ax1.set_ylabel("Electron density [m$^{-3}$]", color="tab:blue", fontsize=18)
ax1.tick_params(axis='y', labelcolor="tab:blue", labelsize=18)
ax1.tick_params(axis='x', labelsize=18)

ax1.set_xlim(t_utc[0], t_utc[-1])

ax2 = ax1.twinx()
ax2.plot(t_utc, nlp_latitude, label="Latitude", linewidth=1.5, color="tab:red", alpha=0.7)
ax2.set_ylabel("Latitude [deg]", color="tab:red", fontsize=18)
ax2.tick_params(axis='y', labelcolor="tab:red", labelsize=18)

fig.suptitle("Electron Density and Latitude vs Time", fontsize=18)
fig.tight_layout()
ax1.grid(True, linestyle="--", alpha=0.4)

plt.show()


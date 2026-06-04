#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import numpy as np
import matplotlib.pyplot as plt
from cdflib import CDF, cdfepoch

cdf_file = r"F:SW_OPER_FAC_LLS_2F_20180319T000000_20180319T235959_0101.cdf"
cdf = CDF(cdf_file)

epoch = cdf.varget("Timestamp")     
fac   = cdf.varget("FAC") 
lat   = cdf.varget("Latitude")
lon   = cdf.varget("Longitude")
flags = cdf.varget("Flags")

time = cdfepoch.to_datetime(epoch)

good = flags == 0

time = time[good]
fac  = fac[good]
lat  = lat[good]
lon  = lon[good]

seconds = (time - time.astype("datetime64[D]")) / np.timedelta64(1, "s")

start_sec = 0 * 3600 + 30*60
end_sec   = 3 * 3600 + 30*60

mask = (seconds >= start_sec) & (seconds <= end_sec)

time = time[mask]
fac  = fac[mask]
lat  = lat[mask]
lon  = lon[mask]

fig, ax1 = plt.subplots(figsize=(12,5))

ax1.plot(time, fac, color="blue", linewidth=0.8)
ax1.set_xlabel("UTC Time", fontsize=18)
ax1.set_ylabel("FAC (µA/m²)", color="blue", fontsize=18)
ax1.tick_params(axis="y", labelcolor="blue", labelsize=18)
ax1.tick_params(axis="x", labelsize=18)
ax1.grid(True)

ax2 = ax1.twinx()
ax2.plot(time, lat, color="red", linewidth=2.0, alpha=0.7)
ax2.set_ylabel("Latitude (°)", color="tab:red", fontsize=18)
ax2.tick_params(axis="y", labelcolor="tab:red", labelsize=18)

ax1.set_xlim(time[0], time[-1])

plt.title("Swarm AC FAC and Latitude", fontsize=18)
plt.tight_layout()
plt.show()


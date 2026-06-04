#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime, timedelta

FILENAME = r"C:\Users\petro\Downloads\j5f1818078"
DT = 0.05

T_START = datetime(2018, 3, 19, 0, 0, 0)
T_END   = datetime(2018, 3, 19, 4, 0, 0)

Ei = np.array([
    30000, 20400, 13900, 9450, 6460,
    4400, 3000, 2040, 1392, 949,
    949, 646, 440, 300, 204,
    139, 95, 65, 44, 30
], dtype=float)

dEi = np.array([
    9600, 8050, 5475, 3720, 2525,
    1730, 1180, 804, 545.5, 373,
    373, 254.5, 173, 118, 80.5,
    54.5, 37, 25.5, 17.5, 14
], dtype=float)

Gi_e = np.array([
    0.725, 0.534, 0.412, 0.315, 0.266,
    0.199, 0.147, 0.107, 0.0803, 0.0562,
    np.nan, 0.0410, 0.0296, 0.0203, 0.0140,
    0.0104, 0.00708, 0.00562, 0.00386, 0.00239
], dtype=float)

EV_TO_J = 1.602176634e-19

def decompress_counts(I):
    I = int(I)
    X = I & 0x1F
    Y = (I >> 5) & 0x0F
    return (X + 32) * (2 ** Y) - 33


def read_ssj_file(filename):
    raw = np.fromfile(filename, dtype=">u2")
    return raw.reshape((-1, 2640))

def extract_energy_flux(records):

    times_sec = []
    eflux = []

    times_min = []
    lat_min = []

    ch_offset = 18
    
    for rec in records:

       
        year = int(rec[4]) + 1950
        doy  = int(rec[0])
        hour = int(rec[1])
        minute = int(rec[2])
        second = int(rec[3])

        t0 = datetime(year, 1, 1) + timedelta(
            days=doy - 1,
            hours=hour,
            minutes=minute,
            seconds=second
        )

        
        i = int(rec[5])
        if i <= 1800:
            lat = (i - 900) / 10.0
        else:
            lat = (i - 4995) / 10.0

        times_min.append(t0)
        lat_min.append(lat)

        
        for sec in range(60):
            base = 15 + sec * 43
            times_sec.append(t0 + timedelta(seconds=sec))

            Ci = np.zeros(20)
            for ch in range(20):
                v = decompress_counts(rec[base + ch_offset + ch])
                Ci[ch] = v if v > 0 else np.nan

            if np.count_nonzero(~np.isnan(Ci)) < 5:
                eflux.append(np.nan)
                continue

            Ji = Ci / (Gi_e * DT)
            JEi = Ji * Ei * EV_TO_J
            JE = np.nansum(JEi * dEi)

            eflux.append(JE * np.pi * 1e4 * 1e3)

    return (
        np.array(times_sec),
        np.array(eflux),
        np.array(times_min),
        np.array(lat_min)
    )


records = read_ssj_file(FILENAME)
t_sec, EF, t_min, lat_min = extract_energy_flux(records)

mask_sec = (t_sec >= T_START) & (t_sec <= T_END)
mask_min = (t_min >= T_START) & (t_min <= T_END)


full_index = pd.date_range(T_START, T_END, freq="s")


ef_series = pd.Series(EF[mask_sec], index=pd.to_datetime(t_sec[mask_sec]))
ef_full = ef_series.reindex(full_index).interpolate("linear")


lat_series_min = pd.Series(lat_min[mask_min], index=pd.to_datetime(t_min[mask_min]))
lat_full = lat_series_min.reindex(full_index).interpolate("time")

fig, ax1 = plt.subplots(figsize=(12,5))

ax1.plot(ef_full.index, ef_full.values, color="tab:blue", label="Electron Energy Flux")
ax1.set_ylabel("Energy Flux (mW m$^{-2}$)", color="tab:blue", fontsize=18)
ax1.tick_params(axis="y", labelcolor="tab:blue", labelsize=18)
ax1.tick_params(axis="x", labelsize=18)
ax1.set_xlabel("UTC Time", fontsize=18)
ax1.grid(True)

ax2 = ax1.twinx()
ax2.plot(lat_full.index, lat_full.values, color="tab:red", label="Geodetic Latitude")
ax2.set_ylabel("Geodetic Latitude (°)", color="tab:red", fontsize=18)
ax2.tick_params(axis="y", labelcolor="tab:red", labelsize=18)

ax1.set_xlim(T_START, T_END)
ax1.set_title("SSJ5 F18 Electron Energy Flux and Geodetic Latitude", fontsize=18)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=18)

plt.tight_layout()
plt.show()


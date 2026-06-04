#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter

filepath = r"F:\Scintillation data\Ny Ålesund\2018\March\20180319_NYA_REDOBS_gps.txt"
GPS_WEEK = 1982
GPS_EPOCH = pd.Timestamp("1980-01-06", tz='UTC') 

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if line.strip().startswith("GPS TOW"):
        header_line = i
        break

header_cols = [h.strip() for h in lines[header_line].strip().split(',')]
data_lines = lines[header_line+1:]
data = [line.strip().split(',') for line in data_lines if line.strip()]

df = pd.DataFrame(data, columns=header_cols)
df.columns = [c.strip() for c in df.columns]  

for col in df.columns:
    try:
        df[col] = df[col].astype(float)
    except ValueError:
        pass

df['datetime_utc'] = df['GPS TOW'].apply(
    lambda tow: GPS_EPOCH + pd.to_timedelta(GPS_WEEK*7*24*3600 + tow, unit='s')
)

df['utc_hour'] = df['datetime_utc'].dt.hour + df['datetime_utc'].dt.minute / 60
df_window = df[(df['utc_hour'] >= 0) & (df['utc_hour'] <= 3)]
print(f"Rows in 06:00–11:00 UTC: {len(df_window)}")

df_window = df_window.drop_duplicates(subset=['PRN', 'datetime_utc'])

mask_sigma = (df_window['Lock Time'] > 240) & (df_window['Elv'] > 15) & (df_window['60SecSigma'] <= 3)
mask_s4    = (df_window['Lock Time'] > 60)  & (df_window['Elv'] > 15)

df_sigma = df_window.loc[mask_sigma].groupby(['PRN', 'datetime_utc']).mean().reset_index()
df_s4    = df_window.loc[mask_s4].groupby(['PRN', 'datetime_utc']).mean().reset_index()

print(f"sigma rows={len(df_sigma)}, s4 rows={len(df_s4)}")

prns = sorted(df_window['PRN'].unique())
cmap = plt.colormaps['tab10']
colors = {prn: cmap(i % 10) for i, prn in enumerate(prns)}

def apply_x_limits(ax, df):
    xmin = df['datetime_utc'].min().tz_convert(None)
    xmax = df['datetime_utc'].max().tz_convert(None)
    ax.set_xlim(xmin, xmax)

if not df_sigma.empty:
    fig, ax = plt.subplots(figsize=(12,6))

    for idx, (prn, grp) in enumerate(df_sigma.groupby('PRN')):
        ax.plot(grp['datetime_utc'].dt.tz_convert(None),
                grp['60SecSigma'],
                label=f"PRN {int(prn)}",
                color=colors[prn],
                linestyle=linestyles[idx % len(linestyles)])

    apply_x_limits(ax, df_sigma)

    ax.set_xlabel("Time (UTC)", fontsize=18)
    ax.set_ylabel("Phase Scintillation (Sigma 60s)", fontsize=18)
    ax.set_title("Phase Scintillation (60s Sigma)", fontsize=18)

    ax.tick_params(axis='both', labelsize=18)

    ax.xaxis.set_major_formatter(DateFormatter('%H:%M'))

    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.2, 0.4, 0.8, 1])

    ax.legend(fontsize=18, ncol=2)

    plt.tight_layout()
    plt.show()
else:
    print("No sigma data in this window to plot.")
    
if not df_s4.empty:
    fig, ax = plt.subplots(figsize=(12,6))

    for idx, (prn, grp) in enumerate(df_s4.groupby('PRN')):
        ax.plot(grp['datetime_utc'].dt.tz_convert(None),
                grp['S4'],
                label=f"PRN {int(prn)}",
                color=colors[prn],
                linestyle=linestyles[idx % len(linestyles)])

    apply_x_limits(ax, df_s4)

    ax.set_xlabel("Time (UTC)", fontsize=18)
    ax.set_ylabel("Amplitude Scintillation (S4)", fontsize=18)
    ax.set_title("Amplitude Scintillation (S4)", fontsize=18)

    ax.tick_params(axis='both', labelsize=18)

    ax.xaxis.set_major_formatter(DateFormatter('%H:%M'))

    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.2, 0.4, 0.8, 1])

    ax.legend(fontsize=18, ncol=2)

    plt.tight_layout()
    plt.show()
else:
    print("No S4 data in this window to plot.")


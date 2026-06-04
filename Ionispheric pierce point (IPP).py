#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
import numpy as np
import glob
import os
from datetime import datetime, timezone, timedelta
import re

ny_aalesund_lat = 78.9243
ny_aalesund_lon = 11.9312
gps_folder = r"F:\Scintillation data\Ny Ålesund\2017\July"
iono_height = 350.0 

keep_sigtypes = [1]  

GPS_EPOCH = datetime(1980, 1, 6, tzinfo=timezone.utc)


def calculate_ipps_vectorized(lat_rec, lon_rec, az_deg, el_deg, iono_height=350):
    R_E = 6371.0
    az = np.radians(az_deg)
    el = np.radians(el_deg)
    mask = el > 0
    ipp_lat = np.full_like(az, np.nan, dtype=float)
    ipp_lon = np.full_like(az, np.nan, dtype=float)
    x = (R_E * np.cos(el)) / (R_E + iono_height)
    x = np.clip(x, -1.0, 1.0)
    psi = (np.pi / 2) - el - np.arcsin(x)
    rec_lat_rad = np.radians(lat_rec)
    rec_lon_rad = np.radians(lon_rec)
    ipp_lat[mask] = np.arcsin(
        np.sin(rec_lat_rad) * np.cos(psi[mask]) +
        np.cos(rec_lat_rad) * np.sin(psi[mask]) * np.cos(az[mask])
    )
    delta_lon = np.arcsin(
    (np.sin(psi[mask]) * np.sin(az[mask])) / np.cos(ipp_lat[mask])
    )
    
    ipp_lon[mask] = rec_lon_rad + delta_lon
    ipp_lat_deg = np.degrees(ipp_lat)
    ipp_lon_deg = (np.degrees(ipp_lon) + 180) % 360 - 180
    return ipp_lat_deg, ipp_lon_deg

def extract_gps_week(filepath):
    
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            m = re.match(r'GPS Week[:\s]+(\d+)', line)
            if m:
                return int(m.group(1))
    raise ValueError(f"No GPS Week found in file {filepath}")

def load_gps_file(filepath):
    gps_week = extract_gps_week(filepath)

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    
    for i, line in enumerate(lines):
        if line.strip().startswith("GPS TOW"):
            header_line = i
            break
    else:
        raise ValueError(f"No GPS TOW header found in {filepath}")

    header_cols = [h.strip() for h in lines[header_line].strip().split(',')]
    data_lines = lines[header_line + 1:]
    data = [line.strip().split(',') for line in data_lines if line.strip()]
    df = pd.DataFrame(data, columns=header_cols)

   
    numeric_cols = ['GPS TOW', 'PRN', 'Freq', 'SigType', 'Az', 'Elv', 'CNo', 'Lock Time',
                    'CMC Avg', 'CMC Std', 'S4', 'S4 Cor', '1SecSigma', '3SecSigma', 
                    '10SecSigma', '30SecSigma', '60SecSigma', 'HHMM']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    
    df['datetime_utc'] = df['GPS TOW'].apply(
        lambda tow: GPS_EPOCH + timedelta(weeks=gps_week, seconds=tow)
    )

    df = df[(df['Elv'] > 25) & (df['Lock Time'] > 60)]

    df = df[df['SigType'].isin(keep_sigtypes)]

    df['IPP_Lat'], df['IPP_Lon'] = calculate_ipps_vectorized(
        ny_aalesund_lat, ny_aalesund_lon,
        df['Az'].values, df['Elv'].values,
        iono_height
    )

    df = df.dropna(subset=['IPP_Lat', 'IPP_Lon'])

    df = df.sort_values(['datetime_utc', 'PRN']).reset_index(drop=True)

    return df


month = 7
month_str = f"{month:02d}"

gps_files = sorted(glob.glob(os.path.join(gps_folder, "2017*_NYA_REDOBS_gps.txt")))
month_files = [f for f in gps_files if os.path.basename(f)[4:6] == month_str]

all_ipps_month = []
print(f"Processing month {month_str}, {len(month_files)} files...")

for gps_file in month_files:
    df_ipps = load_gps_file(gps_file)
    if not df_ipps.empty:
        df_ipps['Date'] = os.path.basename(gps_file)[:8]
        all_ipps_month.append(df_ipps)
        print(f"  {os.path.basename(gps_file)} → {len(df_ipps)} IPPs")

if all_ipps_month:
    df_month = pd.concat(all_ipps_month, ignore_index=True)
    df_month = df_month[['datetime_utc', 'PRN', 'Az', 'Elv', 'CNo', 'Lock Time',
                     'S4', '60SecSigma', 'IPP_Lat', 'IPP_Lon', 'Date']]
    out_csv = f"gps_ipps_2017_{month_str}.csv"
    df_month.to_csv(out_csv, index=False, float_format="%.6f")
    print(f"\nSaved {len(df_month)} IPPs for month {month_str} → {out_csv}")
else:
    print(f"No IPPs computed for month {month_str}")


#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
import numpy as np
from datetime import timedelta

GPS_IPP_FILE = r"F:\IPPS\2018\gps_ipps_2018_12.csv"        
NORSAT_FILE = r"F:\NORSAT PASSES\2018\norsat_passes_2018_12.csv"    
OUTPUT_FILE = "gps_norsat_conjunctions_2018_12.csv"
MAX_DISTANCE_KM = 300                 
TIME_WINDOW_MIN = 2                   

ny_lat = 78.9243
ny_lon = 11.9312

def haversine(lat1, lon1, lat2, lon2):
    R_E = 6371.0 
    lon2 = np.mod(lon2 + 180, 360) - 180  
    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = np.sin(dlat / 2) ** 2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2) ** 2
    return 2 * R_E * np.arcsin(np.sqrt(a))


df_ipps = pd.read_csv(GPS_IPP_FILE, parse_dates=['datetime_utc'])
df_norsat = pd.read_csv(NORSAT_FILE, parse_dates=['AOS', 'LOS', 'Time_of_Closest'])


df_ipps['datetime_utc'] = pd.to_datetime(df_ipps['datetime_utc'], utc=True)
df_norsat['Time_of_Closest'] = pd.to_datetime(df_norsat['Time_of_Closest'], utc=True)


ipp_distances = haversine(ny_lat, ny_lon, df_ipps['IPP_Lat'].values, df_ipps['IPP_Lon'].values)
max_ipp_radius = np.max(ipp_distances)
print(f"Max IPP radius from Ny-Ålesund: {max_ipp_radius:.1f} km")

norsat_distances = haversine(ny_lat, ny_lon, df_norsat['Lat_at_Closest'].values, df_norsat['Lon_at_Closest'].values)
df_norsat_filtered = df_norsat[norsat_distances <= max_ipp_radius].copy()
print(f"NorSat passes inside IPP radius: {len(df_norsat_filtered)} / {len(df_norsat)}")


results = []


for idx, pass_row in df_norsat_filtered.iterrows():
    closest_time = pass_row['Time_of_Closest']  
    
    
    if pd.isna(closest_time):
        continue

    start_time = closest_time - timedelta(minutes=TIME_WINDOW_MIN)
    end_time = closest_time + timedelta(minutes=TIME_WINDOW_MIN)

    
    mask_time = (df_ipps['datetime_utc'] >= start_time) & (df_ipps['datetime_utc'] <= end_time)
    ipps_near_pass = df_ipps.loc[mask_time].copy()
    
    if ipps_near_pass.empty:
        continue
    
    
    lat_ns = pass_row['Lat_at_Closest']
    lon_ns = pass_row['Lon_at_Closest']
    
    ipps_near_pass['distance_km'] = haversine(
        lat_ns, lon_ns,
        ipps_near_pass['IPP_Lat'].values,
        ipps_near_pass['IPP_Lon'].values
    )
    
 
    ipps_near_pass['Time_to_Closest_s'] = (
        ipps_near_pass['datetime_utc'] - closest_time
    ).dt.total_seconds()
    
  
    ipps_near_pass = ipps_near_pass[ipps_near_pass['distance_km'] <= MAX_DISTANCE_KM]
  
    ipps_near_pass['NorSat_Pass'] = idx
    
    results.append(ipps_near_pass)

if results:
    df_conjunctions = pd.concat(results, ignore_index=True)
    df_conjunctions.to_csv(OUTPUT_FILE, index=False, float_format="%.3f")
    print(f"Found {len(df_conjunctions)} GPS IPPs near NorSat passes. Saved to {OUTPUT_FILE}")
else:
    print("No conjunctions found within the criteria.")


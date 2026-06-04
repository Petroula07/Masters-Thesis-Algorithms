#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import h5py
import numpy as np
import pandas as pd
import glob
import os

ny_lat = 78.9243       
ny_lon = 11.9312       
distance_threshold_km = 2000.0  

norsat_folder = r"F:\orbit\2017\December"
month = 12  
month_str = f"{month:02d}"  
year = 2017

def haversine(lat1, lon1, lat2, lon2):

    R_E = 6371.0  

   
    lon2 = np.mod(lon2 + 180, 360) - 180

    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = np.sin(dlat / 2)**2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2)**2
    return 2 * R_E * np.arcsin(np.sqrt(a))


def detect_norsat_passes(times, lat, lon, threshold_km):
    
    distances = haversine(ny_lat, ny_lon, lat, lon)
    inside = distances <= threshold_km
    passes = []
    if not np.any(inside):
        return passes

   
    diff = np.diff(inside.astype(int))
    aos_idx = np.where(diff == 1)[0] + 1  
    los_idx = np.where(diff == -1)[0] + 1  

   
    if inside[0]:
        aos_idx = np.insert(aos_idx, 0, 0)
    if inside[-1]:
        los_idx = np.append(los_idx, len(inside) - 1)

   
    for start, end in zip(aos_idx, los_idx):
        segment_distances = distances[start:end + 1]
        min_idx = np.argmin(segment_distances)
        closest_idx = start + min_idx

        passes.append({
            "AOS": times[start],
            "LOS": times[end],
            "Duration_s": (times[end] - times[start]).total_seconds(),
            "Min_Distance_km": float(segment_distances[min_idx]),
            "Lat_at_Closest": float(lat[closest_idx]),
            "Lon_at_Closest": float(lon[closest_idx]),
            "Time_of_Closest": times[closest_idx], 
        })
    return passes


if __name__ == "__main__":
    pattern = os.path.join(norsat_folder, f"NorSat-1-orbit-{year}{month_str}*.h5f")
    norsat_files = sorted(glob.glob(pattern))
    all_passes = []

    if not norsat_files:
        print(f"No NorSat-1 files found for {year}-{month_str} in folder: {norsat_folder}")
        exit()

    for fpath in norsat_files:
        try:
            with h5py.File(fpath, "r") as f:
                times_unix = f["NorSat-1/timestamp"][:] 
                lat = f["NorSat-1/latitude"][:]
                lon = f["NorSat-1/longitude"][:]

                
                mask = np.isfinite(lat) & np.isfinite(lon)
                times_unix, lat, lon = times_unix[mask], lat[mask], lon[mask]

                times = pd.to_datetime(times_unix, unit='s', utc=True)

                passes = detect_norsat_passes(times, lat, lon, distance_threshold_km)
                for p in passes:
                    p["Date"] = os.path.basename(fpath)[:8]
                    all_passes.append(p)

        except Exception as e:
            print(f"Error reading {fpath}: {e}")

    if all_passes:
        df_passes = pd.DataFrame(all_passes)
        out_csv = f"norsat_passes_{year}_{month_str}.csv"
        df_passes.to_csv(out_csv, index=False, float_format="%.4f")
        print(f"Saved {len(df_passes)} NorSat-1 passes for {year}-{month_str} → {out_csv}")
    else:
        print(f"No NorSat-1 passes detected for {year}-{month_str}")


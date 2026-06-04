#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
import matplotlib.pyplot as plt
import glob
import os

folder = r"F:\Conjuctions"
files = sorted(glob.glob(os.path.join(folder, "gps_norsat_conjunctions_*.csv")))

if not files:
    print("No CSV files found in folder!")
    exit()

print(f"Loading {len(files)} files:")
for f in files:
    print("   ", os.path.basename(f))

df_list = [pd.read_csv(f) for f in files]
df = pd.concat(df_list, ignore_index=True)

df = df.dropna(subset=["S4", "60SecSigma"])

print(f"\n Total valid rows loaded: {len(df)}")

def classify_s4(s4):
    if s4 <= 0.3:
        return "Weak"
    elif s4 <= 0.6:
        return "Moderate"
    else:
        return "Strong"

def classify_sigma(sig):
    if sig <= 0.1:
        return "Weak"
    elif sig <= 0.3:
        return "Moderate"
    else:
        return "Strong"

df["Amp_Class"] = df["S4"].apply(classify_s4)
df["Phase_Class"] = df["60SecSigma"].apply(classify_sigma)

amp_counts = df["Amp_Class"].value_counts().reindex(
    ["Weak", "Moderate", "Strong"],
    fill_value=0
)

phase_counts = df["Phase_Class"].value_counts().reindex(
    ["Weak", "Moderate", "Strong"],
    fill_value=0
)

amp_percent = (amp_counts / len(df)) * 100
phase_percent = (phase_counts / len(df)) * 100

print("Amplitude Scintillation (S4)")
print("Counts:\n", amp_counts)
print("\nPercentages (%):\n", amp_percent.round(2))
print("Phase Scintillation (60SecSigma)")
print("Counts:\n", phase_counts)
print("\nPercentages (%):\n", phase_percent.round(2))
print(f"\nT otal conjunction points analyzed: {len(df)}")

strong_events = df[
    (df["Amp_Class"] == "Strong") |
    (df["Phase_Class"] == "Strong")
]

strong_events = strong_events.sort_values(by=["datetime_utc"])

print("\n Strong scintillation events (sorted by datetime):\n")

if strong_events.empty:
    print(" No strong scintillation events found.")
else
    for _, row in strong_events.iterrows():
        print(
            f"{row['datetime_utc']} | "
            f"PRN {int(row['PRN'])} | "
            f"S4={row['S4']:.2f} ({row['Amp_Class']}) | "
            f"Sigma60={row['60SecSigma']:.2f} ({row['Phase_Class']})"
        )

print(f"\n Total strong events found: {len(strong_events)}")

plt.figure()
plt.hist(df["S4"], bins=30, edgecolor='black')
plt.title("Histogram of Amplitude Scintillation (S4)", fontsize=12)
plt.xlabel("S4", fontsize=12)
plt.ylabel("Count", fontsize=12)
plt.xticks(fontsize=12)
plt.yticks(fontsize=12)
plt.grid(True)
plt.show()

plt.figure()
plt.hist(df["60SecSigma"], bins=30, edgecolor='black')
plt.title("Histogram of Phase Scintillation (60SecSigma)", fontsize=12)
plt.xlabel("60-sec Phase Sigma", fontsize=12)
plt.ylabel("Count", fontsize=12)
plt.xticks(fontsize=12)
plt.yticks(fontsize=12)
plt.grid(True)
plt.show()


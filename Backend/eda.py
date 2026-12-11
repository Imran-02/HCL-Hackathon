import os
import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv("Backend/data/01_machine_sensor_history.csv")
os.makedirs("Backend/eda_plots", exist_ok=True)

# missing clms
missing = df.isna().sum()
print(missing)

# missing for each machine (row)
missing_per_machine = df.isna().sum(axis=1).groupby(df["machine_id"]).sum()

# two bar chart
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("A1 - Data Quality: Missing Values", fontsize=14, fontweight="bold")

missing.plot(kind="bar", ax=ax1, color="tomato")
ax1.set_title("Missing values per column")
ax1.set_ylabel("Count")

missing_per_machine.sort_values().tail(15).plot(kind="barh", ax=ax2, color="slateblue")
ax2.set_title("Top 15 machines with missing values")
ax2.set_xlabel("Count")

plt.tight_layout()
plt.savefig("Backend/eda_plots/A1_missing_values.png")
print("Saved: Backend/eda_plots/A1_missing_values.png")


# Duplicate and conflicting 

# duplicates
exact_duplicates = df.duplicated().sum()

# Conflicts 
no_dups = df.drop_duplicates()
conflicts = no_dups.duplicated(subset=["machine_id", "timestamp"], keep=False).sum()

print("\nExact duplicate rows:", exact_duplicates)
print("Conflicting readings (same machine + time, different values):", conflicts)

# Chart
plt.figure(figsize=(7, 5))
plt.bar(["Exact duplicates", "Conflicting readings"], [exact_duplicates, conflicts],
        color=["orange", "crimson"])
plt.title("A2 - Data Quality: Duplicates and Conflicts", fontweight="bold")
plt.ylabel("Number of rows")
plt.savefig("Backend/eda_plots/A2_duplicates_conflicts.png")
print("Saved: Backend/eda_plots/A2_duplicates_conflicts.png")



# Outliers

sensors = ["temperature_c", "vibration_mm_s", "pressure_psi",
           "rpm", "motor_current_a", "load_fraction"]

# Min, average and max of each sensor
print("\nSensor statistics:")
print(df[sensors].agg(["min", "mean", "max"]).T.round(2))


print("\nOutliers per sensor:")
for col in sensors:
    average = df[col].mean()
    std = df[col].std()
    # values more than 3 standard deviations away from the average
    upper = average + 3 * std
    lower = average - 3 * std
    outliers = ((df[col] > upper) | (df[col] < lower)).sum()
    print(f"  {col}: {outliers}   (normal range {lower:.1f} to {upper:.1f})")

# plot
fig, axes = plt.subplots(1, 6, figsize=(18, 5))
fig.suptitle("A3 - Data Quality: Sensor Value Ranges and Outliers", fontsize=14, fontweight="bold")
for ax, col in zip(axes, sensors):
    ax.boxplot(df[col].dropna())
    ax.set_title(col)
    ax.set_xticks([])
plt.tight_layout()
plt.savefig("Backend/eda_plots/A3_outliers_boxplots.png")
print("Saved: Backend/eda_plots/A3_outliers_boxplots.png")


#  sensors  (correlation)

corr = df[sensors + ["age_years"]].corr().round(2)
print("\nCorrelation between sensors:")
print(corr)

# Heatmap chart
plt.figure(figsize=(9, 7))
plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
plt.colorbar(label="Correlation")
plt.xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
plt.yticks(range(len(corr)), corr.columns)
for i in range(len(corr)):
    for j in range(len(corr)):
        plt.text(j, i, corr.iloc[i, j], ha="center", va="center")
plt.title("B5 - Machine Behaviour: Correlation Between Sensors", fontweight="bold")
plt.tight_layout()
plt.savefig("Backend/eda_plots/B5_sensor_correlation.png")
print("Saved: Backend/eda_plots/B5_sensor_correlation.png")


#  Where failures happen

maint = pd.read_csv("Backend/data/02_maintenance_and_incidents.csv")
failures = maint[maint["record_type"] == "Failure"].copy()
print("\nTotal failures:", len(failures))

# Adding machine type to each failure 
machine_type = df.drop_duplicates("machine_id").set_index("machine_id")["machine_type"]
failures["machine_type"] = failures["machine_id"].map(machine_type)

print("\nFailures by component:")
print(failures["component"].value_counts())
print("\nFailures by machine type:")
print(failures["machine_type"].value_counts())

# Two bar charts
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("C7 - Failures: Which Component and Which Machine Type", fontsize=14, fontweight="bold")

failures["component"].value_counts().plot(kind="bar", ax=ax1, color="crimson")
ax1.set_title("Failures by component")
ax1.set_ylabel("Number of failures")

type_counts = failures["machine_type"].value_counts()
type_counts = type_counts.reindex(["CNC", "Compressor", "Conveyor", "Motor", "Pump"], fill_value=0)
type_counts.plot(kind="bar", ax=ax2, color="teal")
ax2.set_title("Failures by machine type")
ax2.set_ylabel("Number of failures")

plt.tight_layout()
plt.savefig("Backend/eda_plots/C7_failures_by_component_type.png")
print("Saved: Backend/eda_plots/C7_failures_by_component_type.png")


# warning sign before failure


df["timestamp"] = pd.to_datetime(df["timestamp"])
failures["event_timestamp"] = pd.to_datetime(failures["event_timestamp"])

# Join
merged = df.merge(failures[["machine_id", "event_timestamp"]], on="machine_id")

# How many days before the failure happened
merged["days_before"] = (merged["event_timestamp"] - merged["timestamp"]).dt.days

window = merged[(merged["days_before"] >= 0) & (merged["days_before"] <= 14)]

# Average vibration and temperature 
avg = window.groupby("days_before")[["vibration_mm_s", "temperature_c"]].mean().round(2)
print("\nAverage readings by days before failure:")
print(avg)

# Two charts
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("C8 - Failures: Warning Signs in the 14 Days Before Failure (all 71 failures)",
             fontsize=14, fontweight="bold")

ax1.plot(avg.index, avg["vibration_mm_s"], marker="o", color="purple")
ax1.axhline(df["vibration_mm_s"].median(), color="grey", linestyle="--", label="Normal level")
ax1.set_title("Average vibration")
ax1.set_xlabel("Days before failure")
ax1.set_ylabel("Vibration (mm/s)")
ax1.invert_xaxis()
ax1.legend()

ax2.plot(avg.index, avg["temperature_c"], marker="o", color="darkorange")
ax2.axhline(df["temperature_c"].median(), color="grey", linestyle="--", label="Normal level")
ax2.set_title("Average temperature")
ax2.set_xlabel("Days before failure")
ax2.set_ylabel("Temperature (C)")
ax2.invert_xaxis()
ax2.legend()

plt.tight_layout()
plt.savefig("Backend/eda_plots/C8_warning_days_before_failure.png")
print("Saved: Backend/eda_plots/C8_warning_days_before_failure.png")



# sensor readings before each type of component failure


# Join readings with failures (failed component)
merged2 = df.merge(failures[["machine_id", "event_timestamp", "component"]], on="machine_id")
merged2["days_before"] = (merged2["event_timestamp"] - merged2["timestamp"]).dt.days

last3 = merged2[(merged2["days_before"] >= 0) & (merged2["days_before"] <= 3)]

by_component = last3.groupby("component")[["vibration_mm_s", "temperature_c",
                                           "motor_current_a", "pressure_psi"]].mean().round(1)
print("\nAverage readings in the 3 days before failure, by failed component:")
print(by_component)

#bar chart 
by_component.plot(kind="bar", subplots=True, layout=(1, 4), figsize=(18, 5),
                  legend=False, color="steelblue")
plt.suptitle("C9 - Failures: Sensor Readings Before Each Component Failure (last 3 days)",
             fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("Backend/eda_plots/C9_sensor_pattern_by_component.png")
print("Saved: Backend/eda_plots/C9_sensor_pattern_by_component.png")



# failure cost and downtime vs planned maintenance

cost = maint.groupby("record_type")["recorded_cost_inr"].median()
downtime = maint.groupby("record_type")["downtime_hours"].mean()
print("\nTypical cost (Rs):")
print(cost)
print("\nAverage downtime (hours):")
print(downtime)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("D10 - Business: Cost and Downtime of Failures vs Planned Maintenance",
             fontsize=14, fontweight="bold")

cost.plot(kind="bar", ax=ax1, color="darkred")
ax1.set_title("Typical cost per event (Rs)")

downtime.plot(kind="bar", ax=ax2, color="darkblue")
ax2.set_title("Average downtime per event (hours)")

plt.tight_layout()
plt.savefig("Backend/eda_plots/D10_cost_failure_vs_planned.png")
print("Saved: Backend/eda_plots/D10_cost_failure_vs_planned.png")
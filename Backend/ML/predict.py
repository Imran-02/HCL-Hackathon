import sys
from pathlib import Path

import joblib
import pandas as pd

ML_DIR = Path(__file__).resolve().parent
DATA_FILE = ML_DIR.parent / "data" / "01_machine_sensor_history.csv"
MODEL_FILE = ML_DIR / "model.pkl"
sys.path.append(str(ML_DIR))

SENSORS = ["temperature_c", "vibration_mm_s", "pressure_psi", "rpm", "motor_current_a", "load_fraction"]
Z_COLUMNS = [s + "_z" for s in SENSORS]


# load the sensor data
def load_data():
    return pd.read_csv(DATA_FILE, parse_dates=["timestamp"])


# find readings with errors
def find_errors(df):
    missing = df[df[SENSORS].isna().any(axis=1)].copy()
    missing["error"] = "missing value"

    duplicate = df[df.duplicated(keep="first")].copy()
    duplicate["error"] = "duplicate row"

    #  same machine + same time, but different values
    unique_rows = df.drop_duplicates()
    conflict = unique_rows[unique_rows.duplicated(["machine_id", "timestamp"], keep=False)].copy()
    conflict["error"] = "conflicting reading"

    errors = pd.concat([missing, duplicate, conflict])
    return errors[["reading_id", "machine_id", "timestamp", "error"]]


# cleaning data so we can predict on it here removing dup row and keeping one row per time and empty with previous one
def clean_data(df):
    df = df.drop_duplicates()                                  
    df = df.drop_duplicates(["machine_id", "timestamp"], keep="last") 
    df = df.sort_values(["machine_id", "timestamp"]).reset_index(drop=True)
    df[SENSORS] = df.groupby("machine_id")[SENSORS].ffill()            
    return df


# find unusual readings compare each reading with that machine's own average
def find_unusual(df):
    for s in SENSORS:
        average = df.groupby("machine_id")[s].transform("mean")
        spread = df.groupby("machine_id")[s].transform("std")
        df[s + "_z"] = (df[s] - average) / spread        
    def unusual_list(row):
        return ", ".join(s for s in SENSORS if abs(row[s + "_z"]) > 3) 

    df["unusual_sensors"] = df.apply(unusual_list, axis=1)
    return df


# predict risk with the trained model or a simple rule if the model is not ready
def predict_risk(df):
    try:
        model = joblib.load(MODEL_FILE)                 # saved by train.py
        from preprocess import prepare_data            # written by teammate in preprocess.py
        prepared, features = prepare_data()                    # must return one row per row of df
        prepared["risk"] = model.predict_proba(prepared[features])[:, 1]
        df = df.merge(prepared[["machine_id", "timestamp", "risk"]], on=["machine_id", "timestamp"], how="left")
        print("Risk calculated with the trained model\n")
    except Exception as e:
        print(f"Model not ready ({e}) -> using simple rule instead\n")
        biggest_z = df[Z_COLUMNS].abs().max(axis=1)       # most unusual sensor in the reading
        df["risk"] = (biggest_z / 4).clip(0, 1)           # z of 4 or more = risk 1.0

    df["risk_level"] = pd.cut(df["risk"], bins=[-1, 0.4, 0.7, 2], labels=["Low", "Medium", "High"])
    return df


# one row per machine its latest reading + how many errors it has
def machine_report(df, errors):
    latest = df.groupby("machine_id").tail(1)
    report = latest[["machine_id", "machine_type", "timestamp", "risk", "risk_level", "unusual_sensors"]].copy()
    error_count = errors.groupby("machine_id").size()
    report["errors"] = report["machine_id"].map(error_count).fillna(0).astype(int)
    report["risk"] = report["risk"].round(2)
    return report.sort_values("risk", ascending=False)


# Run all steps. main.py can call this too:  from ML.predict import run
def run():
    raw = load_data()
    errors = find_errors(raw)
    data = clean_data(raw)
    data = find_unusual(data)
    data = predict_risk(data)
    report = machine_report(data, errors)
    return report, errors, data


if __name__ == "__main__":
    report, errors, data = run()

    if len(sys.argv) > 1:                                # python ML/predict.py M-001
        machine = sys.argv[1]
        print(report[report.machine_id == machine].to_string(index=False))
        print(f"\nErrors for {machine}:")
        print(errors[errors.machine_id == machine].to_string(index=False))
        print(f"\nUnusual readings for {machine}:")
        unusual = data[(data.machine_id == machine) & (data.unusual_sensors != "")]
        print(unusual[["reading_id", "timestamp", "unusual_sensors"]].to_string(index=False))
    else:
        print("Errors found in data:")
        print(errors["error"].value_counts().to_string(), "\n")
        print("Machines by risk level:")
        print(report["risk_level"].value_counts().to_string(), "\n")
        print("Top 10 risky machines:")
        print(report.head(10).to_string(index=False))
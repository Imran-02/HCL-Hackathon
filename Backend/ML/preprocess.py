import os
import pandas as pd

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

SENSORS = ["temperature_c", "vibration_mm_s", "pressure_psi",
           "rpm", "motor_current_a", "load_fraction"]
MAIN_SIGNALS = ["temperature_c", "vibration_mm_s", "motor_current_a"]


def prepare_data():
    df = pd.read_csv(os.path.join(DATA, "01_machine_sensor_history.csv"), parse_dates=["timestamp"])
    maint = pd.read_csv(os.path.join(DATA, "02_maintenance_and_incidents.csv"), parse_dates=["event_timestamp"])

    # remove duplicates
    df = df.drop_duplicates()

    # Conflicting readings  mark them, then average them into one row

    df["is_conflict"] = df.duplicated(["machine_id", "timestamp"], keep=False).astype(int)
    keys = ["machine_id", "timestamp", "plant", "machine_type", "age_years", "business_criticality"]
    df = df.groupby(keys, as_index=False)[SENSORS + ["is_conflict"]].mean()

    # Missing values
    df["missing_count"] = df[SENSORS].isna().sum(axis=1)


    # comapring with normal
    df = df.sort_values(["machine_id", "timestamp"])
    for col in MAIN_SIGNALS:
        normal = df.groupby("machine_id")[col].transform("median")
        spread = df.groupby("machine_id")[col].transform("std")
        df["dev_" + col] = (df[col] - normal) / spread

        df["avg1d_" + col] = df.groupby("machine_id")["dev_" + col].transform(
            lambda x: x.rolling(4, min_periods=1).mean())
        df["trend3d_" + col] = df.groupby("machine_id")["avg1d_" + col].diff(12).fillna(0)

    # Criticality as a number (machine_type is NOT used - CNC never failed)
    df["criticality"] = df["business_criticality"].map({"Low": 1, "Medium": 2, "High": 3})

    # LABEL: 1 if this machine fails within the next 7 days 
    df["fail_next_7d"] = 0
    failures = maint[maint["record_type"] == "Failure"]
    for _, f in failures.iterrows():
        before = (df["machine_id"] == f["machine_id"]) & \
                 (df["timestamp"] < f["event_timestamp"]) & \
                 (df["timestamp"] >= f["event_timestamp"] - pd.Timedelta(days=7))
        df.loc[before, "fail_next_7d"] = 1

    features = ([f"avg1d_{c}" for c in MAIN_SIGNALS] + [f"trend3d_{c}" for c in MAIN_SIGNALS]
                + ["load_fraction", "age_years", "criticality", "missing_count", "is_conflict"])

    df[features] = df[features].fillna(0)

    return df.reset_index(drop=True), features


if __name__ == "__main__":
    df, features = prepare_data()
    print("Rows after cleaning:", len(df))
    print("Machines:", df["machine_id"].nunique())
    print("Readings labelled 'fails in next 7 days':", df["fail_next_7d"].sum())
    print("Features:", features)
    print(df[["machine_id", "timestamp"] + features[:3] + ["fail_next_7d"]].tail())
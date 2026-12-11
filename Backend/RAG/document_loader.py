
import pandas as pd



def load_documents():
    df = pd.read_csv("../data/02_maintenance_and_incidents.csv")



    documents = []

    for _, row in df.iterrows():
        text = f"""

        Machine: {row['machine_id']}

        Event: {row['record_type']}

        Component: {row['component']}

        Severity: {row['severity']}

        Technician Observation: {row['technician_observation']}

        Downtime: {row['downtime_hours']}
        """

        documents.append({
            "text": text,
            "metadata": {
                "machine_id": row["machine_id"],
                "component": row["component"],
                "record_type": row["record_type"]
            }
        })

    return documents

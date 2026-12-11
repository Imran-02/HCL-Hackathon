import os
import joblib  # saves the trained model into a file
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, precision_score, recall_score

from preprocess import prepare_data

# data after preprocessing
data = prepare_data()

# features are the values the model will use to predict, label is what we want to predict
FEATURES = [
    "temperature_c",
    "vibration_mm_s",
    "pressure_psi",
    "rpm",
    "motor_current_a",
    "load_fraction",
    "age_years",
    "criticality_score",
]
LABEL = "failure_soon"

# split by date
train = data[data["timestamp"] < "2026-09-01"]
test = data[data["timestamp"] >= "2026-09-01"]

# train the model
model = RandomForestClassifier(
    n_estimators=100,  # build 100 decision trees . each tree will vote and  majority wins
    class_weight="balanced",
    min_samples_leaf=5,
    random_state=42,
)
model.fit(train[FEATURES], train[LABEL])

# model looks for test reading and guesses 0 or 1
predictions = model.predict(test[FEATURES])
print("Confusion matrix [[TN, FP], [FN, TP]]:")
print(confusion_matrix(test[LABEL], predictions))
print("Recall (failures caught):", round(recall_score(test[LABEL], predictions), 2))
print(
    "Precision (warnings that were real):",
    round(precision_score(test[LABEL], predictions), 2),
)

# it shows which features were most imp in the prediction. higher the score , more imp the feature is
print("\nFeature importance:")
for name, score in sorted(
    zip(FEATURES, model.feature_importances_), key=lambda x: -x[1]
):
    print(f"  {name}: {score:.2f}")

# Save the trained model
model_path = os.path.join(os.path.dirname(__file__), "model.pkl")
joblib.dump(model, model_path)
print("\nModel saved to", model_path)

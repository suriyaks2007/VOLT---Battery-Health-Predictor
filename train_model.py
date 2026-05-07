import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
import joblib
import numpy as np

# -----------------------------
# LOAD DATASET
# -----------------------------
data = pd.read_csv("battery_data.csv")

# -----------------------------
# FEATURES & TARGET
# -----------------------------
X = data[['cycle_count', 'voltage', 'current', 'temperature', 'capacity']]
y = data['SOH']

# -----------------------------
# SPLIT DATA
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -----------------------------
# TRAIN MODEL
# -----------------------------
model = RandomForestRegressor()
model.fit(X_train, y_train)

# -----------------------------
# EVALUATION
# -----------------------------
pred = model.predict(X_test)

mae = mean_absolute_error(y_test, pred)
r2 = r2_score(y_test, pred)
rmse = np.sqrt(mean_squared_error(y_test, pred))

print("\nModel trained successfully!")
print("Mean Absolute Error (MAE):", round(mae, 2))
print("Model Accuracy (R² Score):", round(r2, 3))
print("Root Mean Square Error:", round(rmse, 2))

# -----------------------------
# SAVE MODEL
# -----------------------------
joblib.dump(model, "model.pkl")
print("\nModel saved as model.pkl")

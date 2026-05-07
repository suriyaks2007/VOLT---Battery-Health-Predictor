import pandas as pd
import matplotlib.pyplot as plt
import joblib
import numpy as np

# -----------------------------
# LOAD DATASET & MODEL
# -----------------------------
data = pd.read_csv("battery_data.csv")
model = joblib.load("model.pkl")

REPLACEMENT_THRESHOLD = 60

print("Battery Health Full Analysis System")
print("------------------------------------")

# -----------------------------
# USER INPUT
# -----------------------------
cycle_count = float(input("Enter Cycle Count: "))
voltage = float(input("Enter Voltage (V): "))
current = float(input("Enter Current (A): "))
temperature = float(input("Enter Temperature (°C): "))
capacity = float(input("Enter Remaining Capacity (Ah): "))

# -----------------------------
# PREDICT SOH
# -----------------------------
input_data = pd.DataFrame(
    [[cycle_count, voltage, current, temperature, capacity]],
    columns=['cycle_count','voltage','current','temperature','capacity']
)

predicted_soh = model.predict(input_data)[0]

print("\nPredicted SOH: {:.2f}%".format(predicted_soh))

# -----------------------------
# BATTERY CONDITION
# -----------------------------
if predicted_soh > 85:
    condition = "Excellent"
elif predicted_soh > 70:
    condition = "Good"
elif predicted_soh > 60:
    condition = "Weak"
else:
    condition = "Replace Battery"

print("Battery Condition:", condition)

# -----------------------------
# REMAINING USEFUL LIFE
# -----------------------------
if predicted_soh <= REPLACEMENT_THRESHOLD:
    print("Battery near replacement stage.")
    cycles_left = 0
else:
    degradation_rate = 0.04
    cycles_left = int((predicted_soh - REPLACEMENT_THRESHOLD) / degradation_rate)
    print("Estimated Remaining Life:", cycles_left, "cycles")

# -----------------------------
# PLOT GRAPH
# -----------------------------
plt.figure(figsize=(8,5))

# Degradation curve
plt.plot(data['cycle_count'], data['SOH'], label="Battery Degradation Curve")

# Replacement threshold line
plt.axhline(y=REPLACEMENT_THRESHOLD, linestyle='--', label="Replacement Threshold (60%)")

# Predicted point
plt.scatter(cycle_count, predicted_soh, marker='o', s=100, label="Current Battery Status")

plt.title("Battery Health Analysis")
plt.xlabel("Charge Cycle Count")
plt.ylabel("State of Health (SOH %)")
plt.legend()
plt.grid(True)

plt.show()

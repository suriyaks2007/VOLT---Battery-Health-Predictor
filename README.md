⚡ VOLT – Battery Health Predictor

VOLT is a Machine Learning-based Battery Health Prediction System developed to predict the **State of Health (SOH)** and **Remaining Useful Life (RUL)** of batteries using key battery parameters such as cycle count, voltage, current, temperature, and capacity.

The project uses a **Random Forest Regression** model for prediction and provides a user-friendly graphical interface built with **Tkinter** for real-time battery analysis and visualization.

---

🚀 Features

* Predicts Battery State of Health (SOH)
* Estimates Remaining Useful Life (RUL)
* Machine Learning-based prediction using Random Forest
* Interactive GUI using Tkinter
* Battery degradation visualization using graphs
* Battery condition classification:

  * Excellent
  * Good
  * Weak
  * Replace Battery
* Prediction history tracking
* Real-time battery health analysis

---

🛠️ Technologies Used

* Python
* Pandas
* NumPy
* Scikit-learn
* Matplotlib
* Tkinter
* Joblib

---

📂 Project Structure

```bash
VOLT/
│
├── battery_gui.py              # Main GUI Application
├── train_model.py              # Model Training Script
├── predict.py                  # Command-line Prediction Script
├── battery_data.csv            # Battery Dataset
├── prediction_history.csv      # Stores Prediction History
├── model.pkl                   # Trained Machine Learning Model
└── README.md
```

---

📊 Dataset Parameters

The dataset contains the following features:

* Cycle Count
* Voltage
* Current
* Temperature
* Capacity
* SOH (Target Variable)

---

🤖 Machine Learning Model

The project uses **Random Forest Regression** because it:

* Handles non-linear relationships effectively
* Provides high prediction accuracy
* Reduces overfitting
* Works well with moderate datasets
* Requires less parameter tuning

---

▶️ How to Run the Project

1️⃣ Install Required Libraries

```bash
pip install pandas numpy matplotlib scikit-learn joblib pillow
```

---

2️⃣ Train the Model

```bash
python train_model.py
```

This generates:

```bash
model.pkl
```

---

3️⃣ Run GUI Application

```bash
python battery_gui.py
```

---

4️⃣ Run Command-Line Prediction

```bash
python predict.py
```

---

📈 Output

The system provides:

* Predicted SOH (%)
* Battery Condition
* Remaining Useful Life (RUL)
* Degradation Graph
* Prediction History

---

🎯 Applications

* Electric Vehicles
* Mobile Devices
* Energy Storage Systems
* Battery Monitoring Systems
* Predictive Maintenance

---

🔮 Future Enhancements

* Web-based deployment
* Deep Learning integration
* Live sensor data support
* Cloud database integration
* Mobile application support

---

👨‍💻 Author

Developed as a Machine Learning Project – **VOLT Battery Health Predictor** ⚡

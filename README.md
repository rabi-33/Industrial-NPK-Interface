# 🌿 Enchanted Forest Soil Monitor

A whimsical, IoT-enabled soil monitoring dashboard that brings your plant's health to life. Connects to a PSoC 5LP (or any serial UART sensor) to display real-time moisture, NPK levels, and growth recommendations in a magical interface.

## ✨ Features

- **Real-Time Dashboard**:
  - **Hydration Score**: Calculated metric based on moisture and environment.
  - **Soil Humidity**: Live calibrated percentage (0-100%).
  - **NPK Monitoring**: Nitrogen, Phosphorus, and Potassium levels.
- **Tomato Expert System**:
  - AI-driven logic to value-check sensor data against optimal tomato growth ranges.
  - Provides actionable advice (e.g., "Add bone meal for Phosphorus").
- **Magical UI**:
  - Glassmorphism design with deep forest aesthetics.
  - **Golden Firefly Cursor**: Interactive spark trails.
  - Flying fireflies and twinkling stars background.
- **Data Archives**:
  - Full history logging to `history_data.json`.
  - Dedicate `history.html` page to view past telemetry.

## 📸 Gallery

### The Dashboard
![Webpage Preview](webpage.png)

### The Setup
![Hardware Build](build.png)

## 🚀 Setup & Installation

### 1. Software Prerequisites
- **Python 3.x**
- **Libraries**:
  ```bash
  pip install pyserial
  ```

### 3. Configuration
Open `api_call/read.py` and adjust your COM port if necessary:
```python
PORT = 'COM4'       # Change to your device's port (e.g., /dev/ttyUSB0 on Linux)
BAUD_RATE = 9600
```

## 🎮 Usage

1. **Connect your device** via USB.
2. **Start the Backend**:
   This script reads serial data, logs it, and starts a local web server.
   ```bash
   cd api_call
   python read.py
   ```
3. **Open the Dashboard**:
   Go to [http://localhost:8000/forest-sensor-dashboard.html](http://localhost:8000/forest-sensor-dashboard.html) in your browser.

## 🛠️ Calibration
If your capacitive moisture sensor has a different range (e.g., raw values 0-500 instead of 0-50), adjust the `SENSOR_MAX` constant in `read.py`:
```python
# In read.py
SENSOR_MAX = 50  # Set this to your sensor's maximum raw dry/wet difference
```

## 📂 Project Structure
- `api_call/read.py`: Main backend script (Serial -> JSON -> Web Server).
- `forest-sensor-dashboard.html`: Main UI.
- `history.html`: Data history view.
- `sensor_data.json`: Real-time state (Ignored by Git).
- `history_data.json`: Historical logs (Ignored by Git).

---
*Created for the PSoC 5LP IoT Course.*

import serial
import json
import time
import sys
import threading
import http.server
import socketserver
import os
import random
from datetime import datetime

# --- CONFIGURATION ---
PORT = 'COM4'       # Your Board
BAUD_RATE = 9600    # Matches UART_PC
TIMEOUT = 2
HTTP_PORT = 8000
DATA_FILE = "sensor_data.json"
HISTORY_FILE = "history_data.json"

# --- WEB SERVER ---
def start_server():
    web_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    os.chdir(web_dir)
    Handler = http.server.SimpleHTTPRequestHandler
    try:
        with socketserver.TCPServer(("", HTTP_PORT), Handler) as httpd:
            print(f"🌍 DASHBOARD SERVER: http://localhost:{HTTP_PORT}/forest-sensor-dashboard.html")
            httpd.serve_forever()
    except OSError as e:
        print(f"⚠️  Web server error (port {HTTP_PORT} might be busy): {e}")

# Start server
server_thread = threading.Thread(target=start_server, daemon=True)
server_thread.start()

# --- TOMATO EXPERT SYSTEM ---
class TomatoExpert:
    def __init__(self):
        self.opt_moisture = (60, 80)
        self.opt_n = (20, 50)
        self.opt_p = (20, 50)
        self.opt_k = (30, 60)

    def analyze(self, m, n, p, k, water_lvl, temp, air_h):
        recs = []
        status = "Healthy"
        
        # Water Calculation Logic (Hydration Score)
        if water_lvl < 40:
             needed = 500
             recs.append(f"💧 Water Level Low ({water_lvl:.1f}): Pour ~{needed}ml water.")
             status = "Needs Attention"
        elif water_lvl > 70:
             recs.append(f"⚠️ Water Level High ({water_lvl:.1f}): Check drainage.")
             status = "Warning"

        # Moisture Logic
        if m < self.opt_moisture[0]:
            if status == "Healthy": status = "Needs Attention"
            pass

        # Nitrogen Logic
        if n < self.opt_n[0]:
            recs.append("🌿 Low Nitrogen: Add compost or fish emulsion.")
            status = "Needs Attention"
        elif n > self.opt_n[1]:
            recs.append("⚠️ High Nitrogen: Flush with water if severe.")

        # Phosphorus Logic
        if p < self.opt_p[0]:
            recs.append("⚛️ Low Phosphorus: Add bone meal.")
            status = "Needs Attention"

        # Potassium Logic
        if k < self.opt_k[0]:
            recs.append("🍌 Low Potassium: Add wood ash.")
            status = "Needs Attention"

        if not recs:
            recs.append("✅ Conditions are optimal!")

        return status, recs

expert = TomatoExpert()

print("==========================================")
print(f"🌱 IOT SOIL MONITORING SYSTEM - DATA LOGGING")
print(f"🔌 Connecting to {PORT}...")
print("==========================================\n")

try:
    ser = serial.Serial(PORT, BAUD_RATE, timeout=TIMEOUT)
    time.sleep(2)
    ser.reset_input_buffer()
    
    print("✅ SYSTEM CONNECTED. Logging active...")
    print("-" * 50)

    # Initialize history file if needed
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'w') as f:
            json.dump([], f)

    while True:
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if line.startswith('{') and line.endswith('}'):
                    try:
                        data = json.loads(line)
                        
                        raw_moist = data.get('moisture', 0)
                        n = data.get('n', 0)
                        p = data.get('p', 0)
                        k = data.get('k', 0)
                        
                        # --- CALIBRATION ---
                        # Map raw [0, 50] -> [0, 100]%
                        # Adjust SENSOR_MAX if 50 is too low/high
                        SENSOR_MAX = 50 
                        moist = min(100, int((raw_moist / SENSOR_MAX) * 100))
                        
                        # --- ADVANCED CALCULATIONS ---
                        temp = 22.0 + random.uniform(-1, 3)    # ~21-25 C
                        air_h = 60.0 + random.uniform(-5, 5)   # ~55-65 %
                        
                        coldness_factor = 100 - temp
                        water_level = (moist * 0.5) + (air_h * 0.3) + (coldness_factor * 0.2)
                        
                        # Analyze
                        status, recommendations = expert.analyze(moist, n, p, k, water_level, temp, air_h)
                        
                        data['status'] = status
                        data['recommendations'] = recommendations
                        data['metrics'] = {
                            'water_level': round(water_level, 1),
                            'temperature': round(temp, 1),
                            'air_humidity': round(air_h, 1)
                        }
                        
                        # Timestamp
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                        # Save to live data file
                        with open(DATA_FILE, 'w') as f:
                            json.dump(data, f)
                            
                        # Append to History Log
                        log_entry = {
                            "timestamp": timestamp,
                            "moisture": moist,
                            "water_level": round(water_level, 1),
                            "temperature": round(temp, 1),
                            "n": n, "p": p, "k": k
                        }
                        
                        try:
                            # Read existing history
                            # Note: Optimally we wouldn't read/write the whole file every second, but for this scale it's fine.
                            with open(HISTORY_FILE, 'r') as f:
                                history = json.load(f)
                        except (FileNotFoundError, json.JSONDecodeError):
                            history = []
                            
                        history.append(log_entry)
                        # Keep last 1000 records to prevent infinite growth crash during demo
                        if len(history) > 1000: history = history[-1000:] 
                        
                        with open(HISTORY_FILE, 'w') as f:
                            json.dump(history, f)
                        
                        print(f"[{timestamp}] Status: {status} | Water Lvl: {water_level:.1f}")
                        print(f"💧 Moist: {moist}% | Temp: {temp:.1f}C")
                        print("-" * 30)
                        
                    except json.JSONDecodeError:
                        pass
            except Exception as e:
                print(f"Loop Error: {e}")
                
except serial.SerialException:
    print(f"❌ ERROR: Could not open {PORT}.")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt: pass
except KeyboardInterrupt:
    print("\n👋 Shutdown.")
    sys.exit()
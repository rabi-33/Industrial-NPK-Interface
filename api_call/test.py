import serial
import json
import time

PORT = 'COM4'       
BAUD_RATE = 9600    

print(f"🕵️ X-RAY SCANNER on {PORT}...")

try:
    ser = serial.Serial(PORT, BAUD_RATE, timeout=2)
    time.sleep(2)
    ser.reset_input_buffer()
    
    while True:
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if not line.startswith('{'): continue
                
                data = json.loads(line)
                bytes_rec = data.get('bytes', 0)
                hex_code = data.get('hex', 'NONE')
                
                print(f"📦 RECEIVED: {bytes_rec} bytes")
                print(f"🔍 HEX CODE: [ {hex_code} ]")
                
                # --- DIAGNOSIS ---
                if hex_code.startswith("01 03 00 1E"):
                    print("🚨 DIAGNOSIS: ECHO DETECTED!")
                    print("   The PSoC is hearing itself. The 'DE' pin is working, but 'RE' is stuck ON.")
                    print("   Check your wiring: Is DE connected to RE?")
                    
                elif hex_code.startswith("01 83"):
                    print("🚨 DIAGNOSIS: SENSOR ERROR!")
                    print("   The sensor is rejecting the command (Wrong Register?).")
                    
                elif bytes_rec >= 7:
                    print("✅ DIAGNOSIS: SUCCESS!")
                    print(f"   Values: N={data['n']} P={data['p']} K={data['k']}")
                
                print("-" * 40)

            except Exception as e:
                pass
                
except KeyboardInterrupt:
    print("Stopped.")
import requests
import time
import sys
import random

API_URL = "http://localhost:8000/user/telemetry/batch"

def send_telemetry(speed, delay, duration_sec):
    print(f"--> Sending telemetry: Speed={speed}, Delay={delay} for {duration_sec}s...")
    start = time.time()
    while time.time() - start < duration_sec:
        try:
            # Add some jitter
            s = max(0, speed + random.uniform(-20, 20))
            d = max(0, delay + random.uniform(-10, 10))
            
            # Construct TelemetryBatch payload
            payload = {
                "user_id": "test_user",
                "interactions": [],
                "sensor_data": {
                    "scroll_speed": s, 
                    "click_delay": d,
                    "scroll_acceleration": 0.0,
                    "click_latency_variance": 0.0
                }
            }
            
            res = requests.post(API_URL, json=payload)
            if res.status_code == 200:
                state = res.json()
                # Print status line (overwrite previous line)
                print(f"    State: Fatigue={state.get('fatigue', 0):.2f} | Focus={state.get('focus', 0):.2f} | Dopamine={state.get('dopamine', 0):.2f} | Mode={state.get('mode', 'N/A')}", end='\r')
            else:
                print(f"\n[!] Error {res.status_code}: {res.text}")
            
            time.sleep(1.0) # Send every second
        except Exception as e:
            print(f"\n[!] Error: {e}")
            break
    print("\n    [Done]")

def main():
    print("=== Lumen Telemetry Mocker (Calibrated) ===")
    print("1. Force FATIGUE -> REST (High Speed/Doom Scrolling)")
    print("2. Force FOCUS (Steady/Moderate Speed)")
    print("3. Force IMMERSION (Slow/Deep Reading)")
    print("4. CALM / IDLE (Zero Activity)")
    print("q. Quit")

    while True:
        choice = input("\nSelect Mode > ").strip().lower()
        
        if choice == '1':
            # Fatigue > 0.7 requires Speed > 1050
            print("\n[Simulating HIGH INTENSITY -> FATIGUE]")
            send_telemetry(speed=3000, delay=50, duration_sec=10)
            
        elif choice == '2':
            # Focus > 0.6 requires Fatigue < 0.4 => Speed < 600
            print("\n[Simulating STEADY FOCUS]")
            send_telemetry(speed=400, delay=150, duration_sec=10)
            
        elif choice == '3':
            # Immersion requires Focus > 0.8 => Fatigue < 0.2 => Speed < 300
            # Also builds dopamine over time
            print("\n[Simulating FLOW STATE (building dopamine)]")
            send_telemetry(speed=150, delay=300, duration_sec=15)
            
        elif choice == '4':
             print("\n[Simulating IDLE / CALM]")
             send_telemetry(speed=0, delay=1000, duration_sec=5)

        elif choice == 'q':
            break

if __name__ == "__main__":
    main()

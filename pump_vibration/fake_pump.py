import json
import random
import time

import paho.mqtt.client as mqtt

TOKEN = "<tokenHere>"
EVERY_SECONDS = 5
HEALTHY_SECONDS = 60   # normal running before the "fault" starts
RISE_PER_MINUTE = 1.0  # how fast the vibration climbs after that (mm/s)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(TOKEN)
client.connect("localhost", 1883)
client.loop_start()

start = time.time()
try:
    while True:
        time.sleep(EVERY_SECONDS)
        fault_minutes = max(0, time.time() - start - HEALTHY_SECONDS) / 60
        vibration = min(2.5 + RISE_PER_MINUTE * fault_minutes, 9.0)
        vibration = round(vibration + random.uniform(-0.15, 0.15), 2)  # sensor noise
        client.publish("v1/devices/me/telemetry", json.dumps({"vibration": vibration}), qos=1)
        print("sent vibration", vibration)
except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()

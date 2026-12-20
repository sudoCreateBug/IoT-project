import json
import time

import paho.mqtt.client as mqtt
import psutil

TOKEN = "<tokenHere>"
HOST = "localhost"
PORT = 1883
# https://thingsboard.io/docs/pe/reference/mqtt-api/getting-connected/
TOPIC = "v1/devices/me/telemetry"
EVERY_SECONDS = 5


def cpu_temperature():
    """CPU temperature in degrees C, or None if this machine can't tell us."""
    if not hasattr(psutil, "sensors_temperatures"):
        return None  # Windows and macOS
    sensors = psutil.sensors_temperatures()
    for name in ("coretemp", "k10temp", "cpu_thermal", "zenpower"):
        if sensors.get(name):
            return sensors[name][0].current
    return None


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print("ThingsBoard refused the connection:", reason_code, "- check TOKEN")
    else:
        print("Connected to ThingsBoard")


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(TOKEN)
client.on_connect = on_connect
client.connect(HOST, PORT)
client.loop_start()

psutil.cpu_percent()  # the first call only starts the stopwatch
try:
    while True:
        time.sleep(EVERY_SECONDS)
        data = {
            "cpu_load": psutil.cpu_percent(),
            "memory_used": psutil.virtual_memory().percent,
        }
        temperature = cpu_temperature()
        if temperature is not None:
            data["cpu_temperature"] = temperature

        if client.is_connected():
            client.publish(TOPIC, json.dumps(data), qos=1)
            print("sent", data)
        else:
            print("not connected, nothing sent")
except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()

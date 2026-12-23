import network, time, ujson, dht
from machine import Pin
from umqtt.simple import MQTTClient

# ---------------- MQTT broker parameters ----------------
BROKER_ADDR = "broker.hivemq.com"
BROKER_PORT = 1883
MQTT_USER = None
MQTT_PW = None
CLIENT_ID = b"D1546805-" + str(time.ticks_ms()).encode()

TOPIC_DATA = b"course/115-1/D1546805/dht"

# ---------------- Wifi parameters ----------------
WIFI_SSID = "cindy-samsung a5"
WIFI_PASS = "835931211"

# ---------------- 硬體腳位設定 ----------------
d = dht.DHT11(Pin(19))
buzzer = Pin(27, Pin.OUT)


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(False)
    time.sleep(0.5)
    wlan.active(True)
    time.sleep(0.5)
    try:
        wlan.config(txpower=8.5)
    except:
        pass
    if not wlan.isconnected():
        print("正在連 Wi-Fi...")
        wlan.connect(WIFI_SSID, WIFI_PASS)
        while not wlan.isconnected():
            time.sleep(0.5)
    print("Wi-Fi 已連線:", wlan.ifconfig()[0])


def connect_mqtt():
    try:
        client = MQTTClient(
            CLIENT_ID,
            BROKER_ADDR,
            port=BROKER_PORT,
            user=MQTT_USER,
            password=MQTT_PW,
        )
        client.connect()
        print("MQTT 已連線!")
        return client
    except Exception as e:
        print("MQTT 連線失敗:", e)
        return None


connect_wifi()
client = connect_mqtt()

while True:
    try:
        d.measure()
        temp = d.temperature()
        hum = d.humidity()
    except:
        temp = 0
        hum = 0

    if temp > 30:
        buzzer.value(1)
        alarm = 1
    else:
        buzzer.value(0)
        alarm = 0

    payload = ujson.dumps({"temp": temp, "hum": hum, "alarm": alarm})
    print("送出:", payload)

    if client:
        try:
            client.publish(TOPIC_DATA, payload)
        except Exception as e:
            print("MQTT 傳送失敗:", e)
            client = connect_mqtt()

    time.sleep(2)

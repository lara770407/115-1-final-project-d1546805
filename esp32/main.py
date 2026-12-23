import network, time, ujson, dht
from machine import Pin
from umqtt.simple import MQTTClient

try:
    import wifi_config as cfg
except ImportError:
    raise SystemExit("找不到 wifi_config.py，請先複製 wifi_config.example.py 並填入設定")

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
    except Exception:
        pass
    if not wlan.isconnected():
        print("正在連 Wi-Fi...")
        wlan.connect(cfg.WIFI_SSID, cfg.WIFI_PASS)
        while not wlan.isconnected():
            time.sleep(0.5)
    print("Wi-Fi 已連線:", wlan.ifconfig()[0])


def connect_mqtt():
    try:
        client_id = b"D1546805-" + str(time.ticks_ms()).encode()
        client = MQTTClient(
            client_id,
            cfg.MQTT_HOST,
            port=cfg.MQTT_PORT,
        )
        client.connect()
        print("MQTT 已連線!")
        return client
    except Exception as e:
        print("MQTT 連線失敗:", e)
        return None


def main():
    connect_wifi()
    client = connect_mqtt()

    while True:
        try:
            d.measure()
            temp = d.temperature()
            hum = d.humidity()
        except Exception:
            print("DHT11 讀取失敗，略過本次上報")
            time.sleep(2)
            continue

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
                client.publish(cfg.TOPIC_DATA, payload)
            except Exception as e:
                print("MQTT 傳送失敗:", e)
                client = connect_mqtt()

        time.sleep(2)


if __name__ == "__main__":
    main()
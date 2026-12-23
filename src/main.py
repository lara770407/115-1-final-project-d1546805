"""電腦端主程式：CLI 互動設定門檻、批次模擬與資料儲存。"""

from sensor import parse_sensor_payload, evaluate_alarm, find_value_recursive
from storage import save_record_csv, summarize_records

CSV_PATH = "data/dht_log.csv"


def get_threshold_from_user():
    """透過 CLI 讀取並驗證使用者設定的溫度警報門檻。"""
    while True:
        raw = input("請輸入溫度警報門檻 (°C，預設 30): ").strip()
        if raw == "":
            return 30.0
        try:
            val = float(raw)
            if 0 <= val <= 60:
                return val
            print("門檻請輸入 0 ~ 60 之間的數字。")
        except ValueError:
            print("輸入格式錯誤，請輸入數字。")


def main():
    print("=== D1546805 溫濕度監測系統（電腦端資料處理工具） ===")
    threshold = get_threshold_from_user()
    print(f"已設定警報門檻：{threshold:.1f} °C\n")

    # 示範批次 MQTT Payload 資料（實際環境可由 paho-mqtt 接收）
    sample_payloads = [
        '{"temp": 23.0, "hum": 62.0, "alarm": 0}',
        '{"temp": 28.5, "hum": 65.0, "alarm": 0}',
        '{"temp": 31.2, "hum": 70.0, "alarm": 1}',
        'invalid_json_data',
    ]

    records = []
    for idx, raw in enumerate(sample_payloads, start=1):
        record = parse_sensor_payload(raw)
        if record is None:
            print(f"[{idx}] 解析失敗，略過無效資料: {raw}")
            continue

        is_alarm = evaluate_alarm(record, threshold)
        status = "警報" if is_alarm else "正常"
        records.append(record)
        save_record_csv(CSV_PATH, record)
        print(
            f"[{idx}] 溫度: {record['temp']:.1f} °C | "
            f"濕度: {record['hum']:.1f} % | 狀態: {status}"
        )

    stats = summarize_records(records)
    print(
        f"\n統計摘要：共 {stats['count']} 筆 | "
        f"平均溫度 {stats['avg_temp']:.2f} °C | "
        f"最高溫度 {stats['max_temp']:.1f} °C | "
        f"平均濕度 {stats['avg_hum']:.2f} %"
    )

    # 示範遞迴函式走訪巢狀 JSON
    nested_event = {"device": "ESP32", "meta": {"sensor": {"temp": 31.2}}}
    found_temp = find_value_recursive(nested_event, "temp")
    print(f"遞迴搜尋巢狀 JSON 的 temp 結果：{found_temp} °C")


if __name__ == "__main__":
    main()

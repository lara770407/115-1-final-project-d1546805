"""資料儲存模組：將感測紀錄寫入 CSV 檔案並計算統計值。"""

import csv
import os
from datetime import datetime


def save_record_csv(filepath, record):
    """將單筆感測讀數附加寫入 CSV 檔案。

    Args:
        filepath (str): CSV 檔案路徑。
        record (dict): 感測讀數 dict。
    """
    folder = os.path.dirname(filepath)
    if folder:
        os.makedirs(folder, exist_ok=True)

    file_exists = os.path.isfile(filepath)
    with open(filepath, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "temp", "hum", "alarm"])
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([timestamp, f"{record['temp']:.1f}", f"{record['hum']:.1f}", record["alarm"]])


def summarize_records(records):
    """計算多筆感測讀數的平均值與最大值。

    Args:
        records (list[dict]): 感測讀數清單。

    Returns:
        dict: 包含 count、avg_temp、max_temp、avg_hum 的統計結果。
    """
    if not records:
        return {"count": 0, "avg_temp": 0.0, "max_temp": 0.0, "avg_hum": 0.0}
    temps = [r["temp"] for r in records]
    hums = [r["hum"] for r in records]
    return {
        "count": len(records),
        "avg_temp": sum(temps) / len(temps),
        "max_temp": max(temps),
        "avg_hum": sum(hums) / len(hums),
    }

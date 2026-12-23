"""感測資料處理模組：解析 JSON、門檻判斷與遞迴搜尋。"""

import json


def parse_sensor_payload(raw_text):
    """將 MQTT JSON 字串解析為標準 dict 格式。

    Args:
        raw_text (str): 原始 JSON 字串。

    Returns:
        dict | None: 解析成功回傳包含 temp/hum/alarm 的 dict，失敗回傳 None。
    """
    try:
        data = json.loads(raw_text)
        if not isinstance(data, dict):
            return None
        return {
            "temp": float(data.get("temp", 0.0)),
            "hum": float(data.get("hum", 0.0)),
            "alarm": int(data.get("alarm", 0)),
        }
    except (ValueError, TypeError):
        return None


def evaluate_alarm(record, temp_threshold=30.0):
    """依據溫度門檻判斷是否觸發警報。

    Args:
        record (dict): 感測讀數 dict。
        temp_threshold (float): 溫度警報門檻 (°C)。

    Returns:
        bool: 若超過門檻或硬體已回報警報則回傳 True。
    """
    return record.get("temp", 0.0) > temp_threshold or record.get("alarm", 0) == 1


def find_value_recursive(obj, target_key):
    """遞迴走訪巢狀 dict/list，尋找指定鍵名的值。

    Args:
        obj: 任意巢狀結構（dict、list 或基本型別）。
        target_key (str): 要搜尋的鍵名。

    Returns:
        找到的值；若不存在則回傳 None。
    """
    # 終止條件 1：非容器型別
    if isinstance(obj, dict):
        # 終止條件 2：找到目標鍵
        if target_key in obj:
            return obj[target_key]
        for value in obj.values():
            result = find_value_recursive(value, target_key)
            if result is not None:
                return result
    elif isinstance(obj, list):
        for item in obj:
            result = find_value_recursive(item, target_key)
            if result is not None:
                return result
    return None

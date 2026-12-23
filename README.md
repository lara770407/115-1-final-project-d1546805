# D1546805 溫濕度與過熱警報監測系統

一套結合 **ESP32 + DHT11 + 蜂鳴器 + MQTT (HiveMQ) + Node-RED Dashboard + Python CLI** 的即時環境監測與異常警報系統，當溫度超過門檻時自動觸發蜂鳴器並於儀表板顯示告警，同時將數據落地儲存為 CSV 供後續分析。

---

## 1. 解決的情境（使用者故事）

> 身為 **宿舍住宿生**，我希望 **當室內溫度超過 30°C 時，能立刻聽到蜂鳴器提醒並在網頁儀表板上看到即時警示**，因為 **宿舍通風不佳且容易悶熱，長時間高溫可能影響電子設備散熱與居住舒適度**。

---

## 2. 硬體清單（BOM）與接線表

| 元件名稱 | 型號 / 規格 | 數量 | 備註 |
| :--- | :--- | :---: | :--- |
| ESP32 開發板 | ESP32-WROOM-32 | 1 | 主控板，MicroPython 韌體 |
| 溫濕度感測器 | DHT11 | 1 | 偵測環境溫度與濕度 |
| 蜂鳴器 | 主動式蜂鳴器 | 1 | 超過門檻時發出警報聲 |
| 麵包板與杜邦線 | 400孔 / 公對母、公對公 | 1 組 | 電路連接用 |
| USB 傳輸線 | Micro-USB / Type-C | 1 | 供電與燒錄程式 |

### 接線表

| 元件 | 元件腳位 | ESP32 腳位 | 工作電壓 | 備註 |
| :--- | :--- | :--- | :---: | :--- |
| DHT11 | VCC | 3V3 | 3.3V | 電源正極 |
| DHT11 | GND | GND | - | 接地 |
| DHT11 | DATA | **GPIO19** | 3.3V | 讀取溫濕度訊號 |
| 主動式蜂鳴器 | VCC / I/O | **GPIO27** | 3.3V | 高電位觸發警報 |
| 主動式蜂鳴器 | GND | GND | - | 接地 |

---

## 3. 系統架構圖與裝置爆炸圖

- 系統與網路架構圖：`docs/architecture.png` *(請放入你的圖片)*
- 裝置設備爆炸圖：`docs/exploded_view.png` *(請放入你的圖片)*

```text
ESP32 (DHT11 + 蜂鳴器)
   │  (Wi-Fi)
   ▼
AP / 手機熱點
   │  (TCP / 1883)
   ▼
MQTT Broker (broker.hivemq.com:1883)
   │
   ├──► Node-RED (1880) ──► 瀏覽器 Dashboard (/ui)
   └──► Python CLI (src/main.py) ──► CSV 歷史紀錄檔
```

---

## 4. MQTT Topic 規劃表

詳見 [`docs/topics.md`](docs/topics.md)。

| Topic | 方向 | Payload 範例 | QoS | Retain | 說明 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `course/115-1/D1546805/dht` | ESP32 → Broker | `{"temp":23,"hum":62,"alarm":0}` | 0 | 否 | 每 2 秒上報溫濕度與警報狀態 |
| `D1546805/aita/esp32/dht/cmd` | Dashboard → ESP32 | `buzzer_off` | 1 | 是 | 預留遠端控制蜂鳴器指令 |

---

## 5. 安裝與執行步驟

### 步驟一：建立 Python 虛擬環境並執行（電腦端）
```bash
# 安裝與同步依賴（uv）
uv sync

# 執行電腦端資料處理與 CLI 互動工具
uv run src/main.py
```

### 步驟二：燒錄 ESP32（MicroPython）
1. 複製 `esp32/wifi_config.example.py` 為 `esp32/wifi_config.py`。
2. 填入現場實際的 Wi-Fi 名稱與密碼（`wifi_config.py` 已列入 `.gitignore`，不會上傳至 GitHub）。
3. 使用 Thonny 將 `esp32/wifi_config.py` 與 `esp32/main.py` 上傳並執行。

### 步驟三：匯入 Node-RED 與開啟 Dashboard
1. 打開 Node-RED（預設 `http://127.0.0.1:1880`）。
2. 右上角選單 `≡` → **Import** → 匯入 `node-red/flow.json`。
3. 點擊右上角 **Deploy（部署）**。
4. 瀏覽器開啟 `http://127.0.0.1:1880/ui` 查看溫濕度儀表板。

---

## 6. 已知問題與未來工作

- **已知問題**：
  - 公共 MQTT Broker (`broker.hivemq.com:1883`) 為公開測試伺服器，實務上缺乏帳密驗證與 TLS 加密。
  - 原先使用 `mqtt.clearsky.idv.tw:8883` 時，因 ESP32 MicroPython SSL/TLS 憑證交握問題導致 `MBEDTLS_ERR_SSL_CONN_EOF`，目前先改以 1883 確保系統穩定運行。
- **未來工作**：
  - 加入雙向控制（從 Node-RED Dashboard 遠端靜音蜂鳴器）。
  - 實作 MQTT 遺囑訊息（LWT），於 ESP32 斷線時自動顯示「離線」。
  - 補上長期歷史數據統計與折線趨勢圖。

---

## 7. 參考資料與 AI 使用聲明

- **參考資料**：
  - MicroPython 官方文件 (`machine`, `dht`, `umqtt.simple`)
  - Node-RED Dashboard 文件
- **AI 使用聲明**：
  - 本專題使用 **Gemini** 協助：排查 ESP32 `Wifi Internal State Error` 與 MQTT `8883 TLS` 錯誤原因、重構與清理超音波程式碼、產生 Node-RED `flow.json` 與專案文件草稿。
  - 本人自行完成：硬體接線與實機除錯、Wi-Fi 與 Broker 測試、Node-RED 匯入部署與驗證，並能解釋每一行程式碼的運作邏輯。

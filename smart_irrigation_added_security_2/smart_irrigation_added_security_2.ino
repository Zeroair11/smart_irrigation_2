#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>
#include <Wire.h>
#include <BH1750.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"

// ================= CONFIG =================
#define WIFI_SSID "YOUR WIFI SSID"
#define WIFI_PASSWORD "YOUR WIFI PASSWORD"
#define SERVER_URL "http://<HOST_IP>/sensor_data"      //host wifi
#define API_KEY "ESP32_SECRET_KEY"  // token bảo mật FastAPI

#define DHTPIN 4
#define DHTTYPE DHT11
#define LIGHT_PIN 33 
#define SOIL_PIN 34
#define RAIN_PIN 35
#define WATER_LEVEL_PIN 32
#define RELAY_PIN 14

DHT dht(DHTPIN, DHTTYPE);

// ================= QUEUE =================
typedef struct {
  int soil;
  float temp;
  float hum;
  int light;
  int rain;
  int waterLevel;
  unsigned long timestamp;
} SensorData;

QueueHandle_t sensorQueue;

volatile int pumpState = 0;

// ================= WIFI =================
void connectWiFi() {
  Serial.println("Connecting to WiFi...");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int retry = 0;
  while (WiFi.status() != WL_CONNECTED && retry < 30) { // retry 30 lần
    delay(500);
    Serial.print(".");
    retry++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi Connected!");
    Serial.print("IP Address: "); Serial.println(WiFi.localIP());
    Serial.print("MAC: "); Serial.println(WiFi.macAddress());
  } else {
    Serial.println("\nFailed to connect to WiFi!");
  }
}

// ================= SENSOR TASK =================
void sensorTask(void *parameter) {
  SensorData data;
  for (;;) {
    //--- Lấy dữ liệu sensor ---
    data.soil = 4095 - analogRead(SOIL_PIN); // hoặc dùng random cho test
    data.temp = dht.readTemperature();
    data.hum = dht.readHumidity();
    data.light = 4095 - analogRead(LIGHT_PIN);
    data.rain = !digitalRead(RAIN_PIN);
    int waterLevelcheck = analogRead(WATER_LEVEL_PIN);
      waterLevelcheck = 4000;
    // data.waterLevel = analogRead(WATER_LEVEL_PIN);
    data.waterLevel = waterLevelcheck;

    // data.soil = random(0,4096);
    // data.temp = random(15,40);
    // data.hum = random(20,90);
    // data.light = random(0,65536);
    // data.rain = random(0,2);
    // data.waterLevel = random(0,4096);

    data.timestamp = millis();

    // ================= KIỂM TRA DỮ LIỆU HỢP LỆ =================
    bool valid = true;

    // Kiểm tra DHT22
    if (isnan(data.temp) || isnan(data.hum)) {
      Serial.println("DHT22 read failed!");
      valid = false;
    }

    // Kiểm tra soil moisture (ADC ESP32: 0–4095)
    if (data.soil < 0 || data.soil > 4095) {
      Serial.println("Soil sensor invalid!");
      valid = false;
    }

    // Kiểm tra ánh sáng (BH1750)
    if (data.light < 0) {
      Serial.println("Light sensor invalid!");
      valid = false;
    }

    // Kiểm tra mực nước
    if (data.waterLevel < 0 || data.waterLevel > 4095) {
      Serial.println("Water level sensor invalid!");
      valid = false;
    }

    // ================= GỬI DỮ LIỆU QUA QUEUE =================
    if (valid) {
      xQueueOverwrite(sensorQueue, &data);
      Serial.println("Sensor task updated queue.");
    } else {
      Serial.println("Sensor data invalid - skipped update.");
    }

    // ================= DELAY =================
    vTaskDelay(pdMS_TO_TICKS(2000));
  }
}

// ================= CONTROL TASK =================
// void controlTask(void *parameter) {
//   SensorData data;
//   int pumpState = 0;
//   pinMode(RELAY_PIN, OUTPUT);
//   digitalWrite(RELAY_PIN, LOW);

//   for (;;) {
//     if (xQueuePeek(sensorQueue, &data, portMAX_DELAY) == pdTRUE) {
//       // PumpState sẽ được update từ commTask
//       digitalWrite(RELAY_PIN, pumpState ? HIGH : LOW);
//     }
//     vTaskDelay(pdMS_TO_TICKS(500));
//   }
// }

void controlTask(void *parameter) {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);   // Mặc định tắt bơm
  for (;;) {
    // Điều khiển relay dựa trên pumpState
    if (pumpState) {
      digitalWrite(RELAY_PIN, HIGH);
    } else {
      digitalWrite(RELAY_PIN, LOW);
    }
    vTaskDelay(pdMS_TO_TICKS(500));
  }
}


// ================= COMM TASK =================
void commTask(void *parameter) {
  SensorData data;
  for (;;) {
    if (xQueuePeek(sensorQueue, &data, portMAX_DELAY) == pdTRUE) {
      if (WiFi.status() == WL_CONNECTED) {
        HTTPClient http;
        Serial.print("Sending POST to: "); Serial.println(SERVER_URL);

        http.begin(SERVER_URL);
        http.addHeader("Content-Type", "application/json");
        http.addHeader("x-api-key", API_KEY);  // Thêm token bảo mật

        StaticJsonDocument<256> doc;
        doc["soil"] = data.soil;
        doc["temp"] = data.temp;
        doc["hum"] = data.hum;
        doc["light"] = data.light;
        doc["rain"] = data.rain;
        doc["water_level"] = data.waterLevel;

        String requestBody;
        serializeJson(doc, requestBody);
        Serial.print("Request Body: "); Serial.println(requestBody);

        int httpResponseCode = http.POST(requestBody);
        Serial.print("HTTP Response Code: "); Serial.println(httpResponseCode);

        if (httpResponseCode > 0) {
          String response = http.getString();
          Serial.print("Server Response: "); Serial.println(response);

          // Parse pump command trả về
          StaticJsonDocument<64> resDoc;
          DeserializationError err = deserializeJson(resDoc, response);
          if (!err && resDoc.containsKey("pump")) {
            pumpState = resDoc["pump"];   // GHI BIẾN DÙNG CHUNG
            Serial.print("Pump command updated: ");
            Serial.println(pumpState);
          } else {
            Serial.println("Failed to parse server JSON");
          }
        } else {
          Serial.println("HTTP POST failed");
        }
        http.end();
      } else {
        Serial.println("WiFi not connected. Cannot send data.");
      }
    }
    vTaskDelay(pdMS_TO_TICKS(5000));
  }
}

// ================= SETUP =================
void setup() {
  Serial.begin(115200);
  delay(500);

  Serial.println("Starting...");

  WiFi.mode(WIFI_STA);

  pinMode(RAIN_PIN, INPUT);
  pinMode(LIGHT_PIN, INPUT);
  dht.begin();

  Wire.begin(21, 22);  // FIX I2C CHO ESP32


  connectWiFi();

  sensorQueue = xQueueCreate(1, sizeof(SensorData));
  xTaskCreate(sensorTask, "Sensor Task", 4096, NULL, 2, NULL);
  xTaskCreate(controlTask, "Control Task", 4096, NULL, 3, NULL);
  xTaskCreate(commTask, "Comm Task", 8192, NULL, 1, NULL);
}

void loop() {
  // Không dùng loop, dùng FreeRTOS tasks
}

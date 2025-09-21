#define BLYNK_TEMPLATE_ID           "TMPL60m9B4MXG"
#define BLYNK_TEMPLATE_NAME         "Quickstart Template"
#define BLYNK_AUTH_TOKEN            "Y1JZjTbZT2-dQ_c6sCzIufpwaUGW0mbq"

// Nhúng thư viện ESP8266 Arduino core và Blynk
#include <Arduino.h>
#include <ESP8266WiFi.h>
#include <BlynkSimpleEsp8266.h>

// Thông tin kết nối WiFi và Blynk
char auth[] = BLYNK_AUTH_TOKEN;
char ssid[] = "Nha Tro CNC Chung Dung";
char pass[] = "10121960";

// Chân kết nối cảm biến độ ẩm đất (soil moisture sensor) với ESP8266
// Trên NodeMCU/WeMos D1 mini, chân ADC duy nhất là A0
const int soilMoisturePin = A0;
// Virtual pin trên Blynk để nhận giá trị độ ẩm
const int blynkMoisturePin = V0;

void setup() {
    // Khởi tạo giao tiếp Serial để debug
    Serial.begin(115200);
    delay(100);
    Serial.println("--- ESP8266 Soil Moisture Sensor with Blynk ---");

    // Kết nối tới Blynk
    Blynk.begin(auth, ssid, pass);
}

void loop() {
    // Yêu cầu Blynk xử lý
    Blynk.run();

    // Đọc giá trị thô từ cảm biến (0-1023)
    int sensorValue = analogRead(soilMoisturePin);

    // Chuyển đổi giá trị thô sang phần trăm độ ẩm
    const int dryValue = 0;    // Giá trị khi đất khô
    const int wetValue = 1023; // Giá trị khi đất ướt
    int moisturePercent = map(sensorValue, dryValue, wetValue, 0, 100);
    moisturePercent = constrain(moisturePercent, 0, 100);

    // In ra Serial Monitor
    Serial.print("Raw: ");
    Serial.print(sensorValue);
    Serial.print(" | Moisture: ");
    Serial.print(moisturePercent);
    Serial.println("%");

    // Gửi dữ liệu lên Blynk App
    Blynk.virtualWrite(blynkMoisturePin, moisturePercent);

    // Đợi 2 giây trước khi đọc lần tiếp theo
    delay(2000);
}

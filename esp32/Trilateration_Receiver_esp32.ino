#include <WiFi.h>
#include <HTTPClient.h>
#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <SPIFFS.h>

// --- グローバル変数 ---
const char* host = ""; // ここにサーバーのIPを入れてください
const char* path = "/factory/receive_rssi.php"; // PHPのパス

const char* targetNamePrefix = "Dummy-";
const char* targetExactName = "PicoW-Target";

struct {
  String ssid;
  String password;
  int m5Number;
} settings;

BLEScan* pBLEScan;
String foundBeaconName = "";
int foundRssi = 0;
bool newDataAvailable = false;

void loadSettings() {
  if (!SPIFFS.begin(true)) { Serial.println("SPIFFS Mount Failed"); return; }
  File file = SPIFFS.open("/settings.txt", "r");
  if (!file) { Serial.println("Failed to open settings.txt"); return; } 
  while (file.available()) {
    String line = file.readStringUntil('\n');
    line.trim();
    if (line.startsWith("SSID:")) { settings.ssid = line.substring(5); }
    else if (line.startsWith("PW:")) { settings.password = line.substring(3); }
    else if (line.startsWith("M5NO:")) { settings.m5Number = line.substring(5).toInt(); }
  }
  file.close();
  Serial.printf("Settings Loaded: M5NO=%d, SSID=%s\n", settings.m5Number, settings.ssid.c_str());
}

void connectToWiFi() {
  WiFi.begin(settings.ssid.c_str(), settings.password.c_str());
  Serial.print("Connecting to WiFi...");
  int connection_tries = 0;
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    connection_tries++;
    if (connection_tries > 20) {
        Serial.println("WiFi connection failed, rebooting...");
        ESP.restart();
    }
  }
  Serial.println("\nConnected!");
  Serial.printf("XIAO ESP32-C3 #%d\n", settings.m5Number);
}

void sendDataToServer(int rssi, String beaconName) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi Disconnected. Cannot send data.");
    return;
  }
  
  HTTPClient http;
  String url = "http://" + String(host) + String(path) +
               "?receiver_id=" + String(settings.m5Number) +
               "&rssi=" + String(rssi) +
               "&mac=" + beaconName;
               
  Serial.println("Sending: " + url);
  
  http.begin(url);
  http.setConnectTimeout(2000);
  int httpCode = http.GET();
  if (httpCode > 0) {
    Serial.printf("[HTTP] GET... code: %d\n", httpCode);
  } else {
    Serial.printf("[HTTP] GET... failed, error: %s\n", http.errorToString(httpCode).c_str());
  }
  http.end();
}

class MyAdvertisedDeviceCallbacks : public BLEAdvertisedDeviceCallbacks {
  void onResult(BLEAdvertisedDevice advertisedDevice) {
    if (advertisedDevice.haveName()) {
      String name = advertisedDevice.getName().c_str();
      
      if (name == targetExactName || name.startsWith(targetNamePrefix)) {
        
        Serial.printf("Found: %s (%d)\n", name.c_str(), advertisedDevice.getRSSI());
        sendDataToServer(advertisedDevice.getRSSI(), name);
      }
    }
  }
};

// --- 初期設定 ---
void setup() {
  Serial.begin(115200);
  loadSettings();
  connectToWiFi();

  BLEDevice::init("");
  pBLEScan = BLEDevice::getScan();
  pBLEScan->setAdvertisedDeviceCallbacks(new MyAdvertisedDeviceCallbacks());
  pBLEScan->setActiveScan(true);
  pBLEScan->setInterval(100);
  pBLEScan->setWindow(99);
  
  Serial.println("System Ready. Starting scan loop...");
}

// --- メインループ ---
void loop() {
  // Wi-Fi再接続処理
  if (WiFi.status() != WL_CONNECTED) {
    connectToWiFi();
  }

  pBLEScan->start(1, false); 
  
  pBLEScan->clearResults();
  
  delay(100);
}

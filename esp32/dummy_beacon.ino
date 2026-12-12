#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>
#include <BLEAdvertising.h>

// ★★★ ここをダミーごとに書き換える ★★★
// 例: "Dummy-01", "Dummy-02", "Dummy-1-1" など
// 重複しないように名前をつけてください
const char* BEACON_NAME = "Dummy-01"; 

// LEDピン番号 (XIAO ESP32C3の場合は 21 ですが、D10などの表記で動かない場合は確認してください)
#define LED_PIN 21 

BLEAdvertising *pAdvertising;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.println("Starting Dummy Beacon...");

  // BLE初期化
  BLEDevice::init(BEACON_NAME);

  // 送信電力の設定 (ターゲットと同じにするのが理想)
  // ESP_PWR_LVL_P9 (+9dBm) 
  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV, ESP_PWR_LVL_P9);

  pAdvertising = BLEDevice::getAdvertising();
  
  BLEAdvertisementData oAdvertisementData = BLEAdvertisementData();
  oAdvertisementData.setFlags(0x06); // General Discoverable Mode
  oAdvertisementData.setName(BEACON_NAME); // ★ここで名前が発信されます
  
  pAdvertising->setAdvertisementData(oAdvertisementData);
  BLEDevice::startAdvertising();
  
  Serial.printf("Dummy Beacon '%s' is advertising!\n", BEACON_NAME);
}

void loop() {
  // 動作していることがわかるようにLEDをチカチカさせる
  digitalWrite(LED_PIN, LOW);  // XIAOはLOWで点灯
  delay(100);
  digitalWrite(LED_PIN, HIGH); // HIGHで消灯
  delay(1900);
}
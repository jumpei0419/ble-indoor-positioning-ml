#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>
#include <BLEAdvertising.h>

// ターゲットビーコン名
const char* BEACON_NAME = "PicoW-Target";

#define LED_PIN 21

BLEAdvertising *pAdvertising;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.println("Starting Target Beacon...");

  // BLE初期化
  BLEDevice::init(BEACON_NAME);

  esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV, ESP_PWR_LVL_P9);

  pAdvertising = BLEDevice::getAdvertising();

  BLEAdvertisementData oAdvertisementData = BLEAdvertisementData();
  oAdvertisementData.setFlags(0x06); // General Discoverable Mode
  oAdvertisementData.setName(BEACON_NAME);

  pAdvertising->setAdvertisementData(oAdvertisementData);
  BLEDevice::startAdvertising();

  Serial.printf("Target Beacon '%s' is advertising!\n", BEACON_NAME);
}

void loop() {
  digitalWrite(LED_PIN, LOW);  // XIAOはLOWで点灯
  delay(100);
  digitalWrite(LED_PIN, HIGH); // HIGHで消灯
  delay(1900);
}

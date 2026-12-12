-- RSSI保存用テーブル
-- 受信機が receive_rssi.php 経由で1件ずつINSERTする
-- target_mac にはビーコンのデバイス名（PicoW-Target / Dummy-01〜Dummy-09）が入る
CREATE TABLE IF NOT EXISTS rssi_readings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    receiver_id INT NOT NULL,
    target_mac VARCHAR(32) NOT NULL,
    rssi INT NOT NULL,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_target_mac_id (target_mac, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 推定位置保存用テーブル
-- PC側の予測結果を api_save_pos.php 経由でINSERTする
CREATE TABLE IF NOT EXISTS target_locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    target_mac VARCHAR(32) NOT NULL,
    calculated_x DOUBLE NOT NULL,
    calculated_y DOUBLE NOT NULL,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

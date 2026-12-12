<?php
// receive_rssi.php
// 修正版：URLパラメータ名を 'mac' に統一

$db_host = 'localhost';
$db_name = 'castella';
$db_user = 'factory';
$db_pass = '***REDACTED***';

// ★修正ポイント1：ここで 'mac' をチェックするように変更しました
if (!isset($_GET['receiver_id']) || !isset($_GET['rssi']) || !isset($_GET['mac'])) {
    die("Error: Missing parameters");
}

$receiver_id = $_GET['receiver_id'];
$rssi = $_GET['rssi'];
$mac = $_GET['mac']; // ここで 'mac' を受け取るので、上と一致して正常動作します

try {
    $pdo = new PDO("mysql:host={$db_host};dbname={$db_name};charset=utf8", $db_user, $db_pass);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

    $stmt = $pdo->prepare("INSERT INTO rssi_readings (receiver_id, target_mac, rssi, timestamp) VALUES (:rid, :mac, :rssi, NOW())");
    
    $stmt->execute([
        ':rid' => $receiver_id,
        ':mac' => $mac,
        ':rssi' => $rssi
    ]);

    echo "OK";

} catch (Exception $e) {
    echo "Error: " . $e->getMessage();
}
?>
<?php
// api_save_pos.php
$db_host = 'localhost'; $db_name = 'castella'; $db_user = 'factory'; $db_pass = '***REDACTED***';
$target_mac = '2c:cf:67:98:e3:3e';

if (!isset($_GET['x']) || !isset($_GET['y'])) die("Missing params");

try {
    $pdo = new PDO("mysql:host={$db_host};dbname={$db_name};charset=utf8", $db_user, $db_pass);
    $stmt = $pdo->prepare("INSERT INTO target_locations (target_mac, calculated_x, calculated_y) VALUES (:mac, :x, :y)");
    $stmt->execute([':mac' => $target_mac, ':x' => $_GET['x'], ':y' => $_GET['y']]);
    echo "OK";
} catch (Exception $e) {
    echo "Error";
}
?>
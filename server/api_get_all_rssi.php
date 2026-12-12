<?php
// api_get_all_rssi.php (完全版: 件数指定・ダミー対応)
header('Content-Type: application/json');

// ★設定: 実験に使う全ビーコンの名前
$target_name = 'PicoW-Target'; 
$dummy_names = [
    'Dummy-01', 'Dummy-02', 'Dummy-03', 
    'Dummy-04', 'Dummy-05', 'Dummy-06', 
    'Dummy-07', 'Dummy-08', 'Dummy-09'
];

// ★設定: 取得件数 (40件/秒なら5秒分)
$limit_count = 200;

$db_host = 'localhost'; $db_name = 'castella'; $db_user = 'factory'; $db_pass = '***REDACTED***';

try {
    $pdo = new PDO("mysql:host={$db_host};dbname={$db_name};charset=utf8", $db_user, $db_pass);
    
    // 検索対象リスト作成
    $all_names = array_merge([$target_name], $dummy_names);
    $placeholders = implode(',', array_fill(0, count($all_names), '?'));

    // ID順で最新データを取得し、それを平均化する
    $sql = "SELECT target_mac, receiver_id, AVG(rssi) as avg_rssi 
            FROM (
                SELECT target_mac, receiver_id, rssi 
                FROM rssi_readings 
                WHERE target_mac IN ($placeholders) 
                ORDER BY id DESC 
                LIMIT $limit_count
            ) as recent_data
            GROUP BY target_mac, receiver_id";
    
    $stmt = $pdo->prepare($sql);
    $stmt->execute($all_names);
    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // データ整形: [名前 => [Rx1, Rx2, Rx3, Rx4]]
    $data_map = [];
    foreach ($all_names as $name) {
        $data_map[$name] = [-100.0, -100.0, -100.0, -100.0]; 
    }

    foreach ($rows as $r) {
        $name = $r['target_mac'];
        $rid = (int)$r['receiver_id'];
        if ($rid >= 1 && $rid <= 4) {
            $data_map[$name][$rid - 1] = (float)$r['avg_rssi'];
        }
    }

    echo json_encode($data_map);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['error' => $e->getMessage()]);
}
?>
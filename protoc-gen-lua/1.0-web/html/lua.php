<?php
header('Content-Type: application/json');

// 確保只有 POST 請求可以存取
if ($_SERVER["REQUEST_METHOD"] != "POST") {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed']);
    exit();
}

// 取得原始的 JSON 資料
$json_data = file_get_contents('php://input');

// 嘗試將 JSON 字串解析成 PHP 物件
$data = json_decode($json_data);

// 檢查解析是否成功
if (json_last_error() !== JSON_ERROR_NONE) {
    http_response_code(400);
    echo json_encode(['error' => 'Invalid JSON data received']);
    exit();
}

// 將 $content 寫入，如果檔案存在，會覆蓋其內容
$filename = 'php_lua.proto';
$content = $data->code;
if (file_put_contents($filename, $content) !== false) {
} else {
	http_response_code(400);
	echo "檔案寫入失敗！";
	exit();
}

// 暫停一下
usleep(0.2 * 1000000);

// 執行指令
$current_dir = getcwd();
$command = "protoc --plugin=protoc-gen-lua=\"/opt/protoc-gen-lua/plugin/protoc-gen-lua\" --lua_out=$current_dir --proto_path=$current_dir php_lua.proto";
$last_line = exec($command, $output, $return_var);

// 檢查是否成功
if ($return_var === 0) {
} else {
	http_response_code(400);
	echo "轉換失敗！請確認語法是否正確！";
	exit();
}

// 暫停一下
usleep(0.2 * 1000000);

// 回傳結果
$gen_content = file_get_contents("php_lua_pb.lua");
echo json_encode(['code' => "$gen_content"]);
?>

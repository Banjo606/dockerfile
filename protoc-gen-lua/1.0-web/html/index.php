<!DOCTYPE html>
<html lang="zh-Hant">
	<head>
		<meta charset="UTF-8">
		<title>Protoc Gen Lua</title>
		<link rel="stylesheet" href="index.css">
	</head>
	<body>
		<div class="header">
			<button id="convert-btn" onclick="handleConvert()">轉檔</button>
			<button id="copy-btn" onclick="copyToClipboard()">複製</button>
			<button id="download-btn" onclick="downloadCode()">下載</button>
		</div>

		<div class="container">
			<div id="leftPanel" class="panel panel-left">
				<textarea id="inputBox" placeholder="請輸入要轉檔成 Lua 的 Protobuf 程式碼..."></textarea>
			</div>
        	<div class="resizer" id="resizer"></div>
			<div id="rightPanel" class="panel panel-right">
				<textarea id="outputCode" placeholder="請點擊「轉檔」，將會自動生成程式碼..."></textarea>
			</div>
		</div>

		<div id="messageBox" class="message-box"></div>
		<div id="loadingOverlay">
			<div class="spinner"></div>
			<p>資料處理中，請稍候...</p>
		</div>

		<script src="https://ajax.googleapis.com/ajax/libs/jquery/3.7.1/jquery.min.js"></script>
		<script src="index.js"></script>
	</body>
</html>

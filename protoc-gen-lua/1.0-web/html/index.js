
const objMessageBox = document.getElementById('messageBox');
const objInputBox = document.getElementById("inputBox");
const objCodeBlock = document.getElementById("outputCode");
const objloadingOverlay = document.getElementById('loadingOverlay');


function keydownListener(event) {
	if (event.key === 'Tab') {
		event.preventDefault();

		const start = this.selectionStart;
		const end = this.selectionEnd;

		this.value = this.value.substring(0, start) + '\t' + this.value.substring(end);

		this.selectionStart = this.selectionEnd = start + 1;
	}
}

function setMessageType(type) {
	objMessageBox.classList.remove('error');
	objMessageBox.classList.remove('warning');
	objMessageBox.classList.remove('info');

	if (type == 1) { objMessageBox.classList.add('error'); }
	if (type == 2) { objMessageBox.classList.add('warning'); }
	if (type == 3) { objMessageBox.classList.add('info'); }
}

function showMessage(type, message, sec) {
	setMessageType(type);

	objMessageBox.innerHTML = message;
	objMessageBox.classList.add('show');

	setTimeout(() => {
		objMessageBox.classList.remove('show');
	}, sec * 1000);
}

function findText(regix, content) {
	const matchText = content.trim().match(regix);
	if (matchText && matchText[1]) {
		return matchText[1];
	}
	return null;
}

function replacePackageName(text) {
	const package = findText(/package\s+([^;]+);/, objInputBox.value);
	const packageName = (package ? package : "protobuf");
	const newText = text.replace(/module\(.*?\)/, `module('${packageName}_pb')`);

	return newText;
}

function handleConvert() {
	if (objInputBox.value.trim() == "") {
		showMessage(2, "請先輸入要轉檔的程式碼！", 3);
		return;
	}

	$.ajax({
		url:"./lua.php",
		method:"post",
		contentType: 'application/json',
		data: JSON.stringify({
			code: objInputBox.value.trim()
		}),
		beforeSend: function() {
			objloadingOverlay.classList.add('show');
		},
		success: function(res){
			console.log(res);

			showMessage(3, "轉換完成！", 2);
			var code = replacePackageName(res.code);
			objCodeBlock.value = code;
		},
		error: function(jqXHR, textStatus, errorThrown) {
			showMessage(1, jqXHR.responseText, 4);
			console.log('Fetch 錯誤:', errorThrown);
			console.log('Fetch 錯誤:', jqXHR.responseText);
		},
		complete: function() {
			objloadingOverlay.classList.remove('show');
		}
	});
}

function copyToClipboard() {
	navigator.clipboard.writeText(objCodeBlock.value).then(() => {
		showMessage(3, "程式碼已複製到剪貼簿！", 2);
	});
}

function downloadCode() {
	const textToSave = objCodeBlock.value;
	if (textToSave.trim() == "") {
		showMessage(2, "不可以下載空檔案，請先轉檔後再試！", 3);
		return;
	}

	const blob = new Blob([textToSave], { type: 'text/plain;charset=utf-8' });
	const url = URL.createObjectURL(blob);

	const a = document.createElement('a');
	a.style.display = 'none';
	a.href = url;

	const fileName = findText(/module\('([^']+)'\)/, textToSave);
	a.download = `${fileName ? fileName : "protobuf"}.lua`;

	document.body.appendChild(a);
	a.click();

	URL.revokeObjectURL(url);
	document.body.removeChild(a);
}

objInputBox.addEventListener('keydown', keydownListener);
objCodeBlock.addEventListener('keydown', keydownListener);

const resizer = document.getElementById('resizer');
const leftPanel = document.getElementById('leftPanel');
const rightPanel = document.getElementById('rightPanel');

resizer.addEventListener('mousedown', (event) => {
	document.addEventListener('mousemove', handleMouseMove);
	document.addEventListener('mouseup', handleMouseUp);
});

function handleMouseMove(event) {
	const containerWidth = resizer.parentElement.offsetWidth;
	const resizerWidth = resizer.offsetWidth;
	const newLeftWidth = event.clientX - leftPanel.getBoundingClientRect().left;

	if (newLeftWidth > 100 && newLeftWidth < containerWidth - 100) {
		const newLeftFlexBasis = (newLeftWidth / containerWidth) * 100;
		const newRightFlexBasis = 100 - newLeftFlexBasis;

		leftPanel.style.flexBasis = `${newLeftFlexBasis}%`;
		rightPanel.style.flexBasis = `${newRightFlexBasis}%`;
	}
}

function handleMouseUp() {
	document.removeEventListener('mousemove', handleMouseMove);
	document.removeEventListener('mouseup', handleMouseUp);
}

document.addEventListener('DOMContentLoaded', () => {
	objInputBox.value =
`syntax="proto2";
package msgPerson;

message Person {
  required int32 id = 1;
  required string name = 2;
  optional string email = 3;

  extensions 10 to max;
}

message Phone {
    extend Person { repeated Phone phones = 10;}
    enum PHONE_TYPE{
        MOBILE = 1;
        HOME = 2;
    }
    optional string num = 1;
    optional PHONE_TYPE type = 2;
}
`;
});

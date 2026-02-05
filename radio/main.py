from flask import Flask, Response, stream_with_context, abort, render_template_string
import subprocess

app = Flask(__name__)

# 確保頻率字串沒有多餘空格
RADIO_STATIONS_LIST = [
    {"frequency": "88.1", "url": "https://stream.ginnet.cloud/live0115lo-89xv/_definst_/fm881/playlist.m3u8", "name": "世新廣播電台"},
    {"frequency": "89.5", "url": "https://stream.rcs.revma.com/e0tdah74hv8uv", "name": "ASIAFM 飛揚調頻"},
    {"frequency": "90.3", "url": "https://stream.rcs.revma.com/zr7xzec59duvv", "name": "好事聯播網 Best Radio"},
    {"frequency": "90.9", "url": "https://stream.ginnet.cloud/live0119lo-p4rb/_definst_/fm909/playlist.m3u8", "name": "佳音廣播電台"},
    {"frequency": "92.1", "url": "https://stream.rcs.revma.com/em90w4aeewzuv", "name": "飛碟聯播網 飛碟電台"},
    {"frequency": "92.3", "url": "https://stream.rcs.revma.com/kydend74hv8uv", "name": "ASIAFM 亞太電台"},
    {"frequency": "92.7", "url": "https://stream.rcs.revma.com/xpgtqc74hv8uv", "name": "ASIAFM 亞洲電台"},
    {"frequency": "93.1", "url": "https://stream.ginnet.cloud/live0130lo-yfyo/_definst_/fm/playlist.m3u8", "name": "台北廣播電台"},
    {"frequency": "93.7", "url": "https://stream.rcs.revma.com/hpeqh9mkc6hvv", "name": "領袖廣播電台"},
    {"frequency": "94.3", "url": "https://stream.rcs.revma.com/pet2dvug1bkvv", "name": "高雄廣播電臺"},
    {"frequency": "96.3", "url": "https://stream.rcs.revma.com/ndk05tyy2tzuv", "name": "中廣音樂網 i Radio"},
    {"frequency": "96.7", "url": "https://stream.rcs.revma.com/srn5f9kmwxhvv", "name": "FM 96.7 環宇廣播電台"},
    {"frequency": "97.5", "url": "https://stream.rcs.revma.com/7mnq8rt7k5zuv", "name": "IC之音竹科廣播"},
    {"frequency": "98.1", "url": "https://stream.rcs.revma.com/pntx1639ntzuv.m4a", "name": "九八新聞台 News98"},
    {"frequency": "98.3", "url": "https://stream.rcs.revma.com/q2m07dc59duvv", "name": "好事聯播網 港都983"},
    {"frequency": "98.9", "url": "https://stream.rcs.revma.com/fkdywbc59duvv", "name": "好事聯播網 Best Radio"},
    {"frequency": "105.9", "url": "https://stream.rcs.revma.com/akqrbx94gbkvv", "name": "講客廣播電臺"},
    {"frequency": "104.3", "url": "https://stream.ginnet.cloud/live0119lo-p4rb/_definst_/fm1043/playlist.m3u8", "name": "GoGoRadio 桃園"},
    {"frequency": "113.4", "url": "https://stream.ginnet.cloud/live0130lo-yfyo/_definst_/am/playlist.m3u8", "name": "臺北廣播電臺 AM 1134"},
    {"frequency": "104.1", "url": "https://flv.ccdntech.com/live/_definst_/mp4:vod117_Live/live1/playlist.m3u8", "name": "正聲廣播公司"}
]

@app.route("/stream")
def list_stations():
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>廣播電台列表</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: sans-serif; max-width: 600px; margin: 40px auto; padding: 20px; background: #f4f4f9; }
            .station-item { 
                background: white; margin: 10px 0; padding: 15px; 
                border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                display: flex; justify-content: space-between; align-items: center;
            }
            .station-link { 
                text-decoration: none; color: white; background: #28a745; 
                padding: 8px 16px; border-radius: 4px; font-weight: bold;
            }
        </style>
    </head>
    <body>
        <h1>📻 廣播電台清單</h1>
        <ul style="list-style: none; padding: 0;">
            {% for s in stations %}
            <li class="station-item">
                <span><b>FM {{ s.frequency }}</b> - {{ s.name }}</span>
                <a class="station-link" href="/stream/{{ s.frequency }}">點擊播放</a>
            </li>
            {% endfor %}
        </ul>
    </body>
    </html>
    """
    return render_template_string(html_template, stations=RADIO_STATIONS_LIST)

@app.route("/stream/<fm_id>")
def stream_audio(fm_id):
    # 修正搜尋：對傳入的 fm_id 與清單中的 frequency 都做 strip() 去除可能看不見的空格
    station = next((item for item in RADIO_STATIONS_LIST if item["frequency"].strip() == fm_id.strip()), None)
    
    if not station:
        # 如果找不到，印出目前的清單供 debug
        print(f"找不到電台: '{fm_id}'")
        abort(404, description=f"Radio station '{fm_id}' not found.")

    m3u8_url = station["url"]
    
    ffmpeg_cmd = [
        'ffmpeg', '-loglevel', 'warning', '-i', m3u8_url,
        '-f', 'mp3', '-acodec', 'libmp3lame', '-ab', '128k', 'pipe:1'
    ]

    try:
        process = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        def generate_stream():
            try:
                while True:
                    data = process.stdout.read(4096)
                    if not data: break
                    yield data
            finally:
                process.terminate()

        return Response(stream_with_context(generate_stream()), mimetype="audio/mpeg")
    except Exception as e:
        return f"Error: {e}", 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080)
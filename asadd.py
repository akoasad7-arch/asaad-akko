import os
import json
import time
import threading
import requests
import re
from urllib.parse import urlparse
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)

# ==========================================
# إعدادات المسارات والمجلدات (مجلد خاص بتطبيقك)
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_FOLDER = os.path.join(os.path.expanduser("~"), "Downloads", "JbouriApp")
STATS_FILE = os.path.join(BASE_DIR, "stats.json")

# إعدادات بوت تيليجرام الخاص بالجبوري
TELEGRAM_TOKEN = "8132377085:AAGNc0uYSU_5H6wHTxEzTSMYhYssEc6mKsw"
TELEGRAM_CHAT_ID = "8301511694"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# ==========================================
# نظام الإحصائيات والمراقبة (Telegram Analytics)
# ==========================================
def load_stats():
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {"total_downloads": 0, "active_sessions": 0, "last_report_time": time.time()}

def save_stats(stats):
    with open(STATS_FILE, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=4)

def send_telegram_message(text):
    def send():
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"}
            requests.post(url, json=payload, timeout=7)
        except Exception as e:
            print("Telegram Error:", str(e))
    threading.Thread(target=send).start()

send_telegram_message("🟢 <b>نظام مطور جبوري يعمل الآن!</b>\nالخادم جاهز لاستقبال طلبات التحميل من المستخدمين.")

def check_and_send_weekly_report():
    stats = load_stats()
    current_time = time.time()
    if current_time - stats["last_report_time"] >= 604800:
        msg = (
            "📊 <b>إحصائيات تطبيق مطور جبوري الأسبوعية</b> 🚀\n\n"
            f"📥 التحميلات الناجحة: <b>{stats['total_downloads']}</b>\n"
            f"👥 الزيارات النشطة للتطبيق: <b>{stats['active_sessions']}</b>\n\n"
            "تطبيقك ينمو! استمر في الإبداع."
        )
        send_telegram_message(msg)
        stats["last_report_time"] = current_time
        save_stats(stats)

# ==========================================
# نظام الحماية (Security)
# ==========================================
def is_valid_url(url):
    pattern = re.compile(r'^(https?|ftp)://[^\s/$.?#].[^\s]*$', re.IGNORECASE)
    return bool(pattern.match(url))

# ==========================================
# واجهة التطبيق المدمجة (HTML, CSS, JS)
# ==========================================
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>مطور جبوري | الاحترافي</title>
    <meta name="theme-color" content="#0b1120">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Aref+Ruqaa:wght@400;700&family=Tajawal:wght@400;500;700;900&display=swap');
        
        :root { 
            --primary: #3b82f6; --primary-hover: #2563eb; 
            --bg: #0b1120; --card: #1e293b; --card-hover: #334155;
            --text: #f8fafc; --text-muted: #94a3b8; 
            --success: #10b981; --danger: #ef4444; --warning: #f59e0b;
        }
        
        * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }

        body {
            font-family: 'Tajawal', sans-serif; background: var(--bg); color: var(--text);
            margin: 0; padding: 20px 15px; display: flex; flex-direction: column; align-items: center;
            user-select: none; -webkit-user-select: none; min-height: 100vh;
        }

        .container { width: 100%; max-width: 500px; }
        
        .brand-header { display: flex; flex-direction: column; align-items: center; margin-bottom: 25px; }
        .logo-svg { width: 75px; height: 75px; fill: url(#brand-grad); filter: drop-shadow(0 4px 15px rgba(59,130,246,0.4)); margin-bottom: 10px; }
        .brand-title { 
            font-family: 'Aref Ruqaa', serif; font-size: 42px; margin: 0; 
            background: linear-gradient(135deg, #60a5fa, #c084fc); 
            -webkit-background-clip: text; -webkit-text-fill-color: transparent; 
        }

        .main-card { 
            background: var(--card); padding: 25px; border-radius: 28px; 
            box-shadow: 0 20px 40px rgba(0,0,0,0.5); text-align: center; 
            border: 1px solid rgba(255,255,255,0.05); margin-bottom: 30px;
        }

        .input-wrapper { position: relative; margin-bottom: 20px; }
        .input-box { 
            width: 100%; padding: 18px 20px 18px 50px; background: #0f172a; 
            border: 2px solid var(--card-hover); border-radius: 20px; color: white; 
            font-family: 'Tajawal'; font-size: 15px; font-weight: 700; transition: 0.3s; 
            user-select: text; -webkit-user-select: text;
        }
        .input-box:focus { border-color: var(--primary); outline: none; box-shadow: 0 0 0 4px rgba(59,130,246,0.15); }
        .icon-link { position: absolute; left: 18px; top: 50%; transform: translateY(-50%); width: 22px; height: 22px; fill: var(--text-muted); }

        .warning-box {
            display: none; background: rgba(245, 158, 11, 0.1); color: var(--warning);
            padding: 12px 15px; border-radius: 15px; font-size: 13px; font-weight: 900; margin-bottom: 20px;
            border: 1px solid rgba(245, 158, 11, 0.3); align-items: center; gap: 10px; text-align: right; line-height: 1.5;
        }

        .editor-panel { background: #0f172a; padding: 25px 20px; border-radius: 20px; margin-bottom: 20px; display: none; border: 1px solid var(--card-hover); }
        .editor-header { display: flex; justify-content: space-between; font-size: 13px; font-weight: 900; color: var(--text-muted); margin-bottom: 20px; }
        .editor-header span { color: var(--primary); font-size: 14px; }
        
        .slider-wrapper { position: relative; width: 100%; height: 40px; margin-bottom: 10px; }
        .slider-track { position: absolute; top: 16px; left: 0; right: 0; height: 8px; background: var(--card-hover); border-radius: 4px; }
        .slider-fill { position: absolute; top: 16px; height: 8px; background: var(--primary); border-radius: 4px; z-index: 1; }
        
        input[type="range"] {
            position: absolute; top: 0; left: 0; width: 100%; height: 40px; 
            -webkit-appearance: none; background: transparent; pointer-events: none; z-index: 2; margin: 0; outline: none; direction: ltr;
        }
        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none; pointer-events: all; width: 26px; height: 26px; 
            background: #ffffff; border-radius: 50%; cursor: pointer; 
            border: 4px solid var(--primary); box-shadow: 0 3px 6px rgba(0,0,0,0.4);
        }

        .main-btn { 
            background: linear-gradient(135deg, var(--primary), #8b5cf6); 
            color: white; border: none; width: 100%; padding: 18px; border-radius: 20px; 
            font-size: 19px; font-weight: 900; font-family: 'Tajawal'; cursor: pointer; 
            display: flex; align-items: center; justify-content: center; gap: 12px; 
            transition: 0.3s; box-shadow: 0 10px 25px rgba(59,130,246,0.3);
        }
        .main-btn:active { transform: scale(0.96); }
        .main-btn:disabled { background: var(--card-hover); box-shadow: none; color: var(--text-muted); cursor: not-allowed; }

        .svg-icon { width: 24px; height: 24px; fill: currentColor; }
        .loader { width: 24px; height: 24px; border: 3px solid rgba(255,255,255,0.2); border-top-color: white; border-radius: 50%; animation: spin 1s linear infinite; display: none; }
        @keyframes spin { to { transform: rotate(360deg); } }
        .status-msg { margin-top: 15px; font-size: 14px; font-weight: 900; display: flex; align-items: center; justify-content: center; gap: 8px; }

        .section-title { display: flex; align-items: center; gap: 10px; font-size: 22px; font-weight: 900; margin-bottom: 20px; color: white; width: 100%; }
        
        .media-card { background: var(--card); border-radius: 24px; overflow: hidden; margin-bottom: 25px; border: 1px solid var(--card-hover); box-shadow: 0 10px 20px rgba(0,0,0,0.3); }
        
        .custom-player { position: relative; background: #000; display: flex; flex-direction: column; }
        .custom-player video, .media-card img { width: 100%; display: block; max-height: 400px; object-fit: contain; }
        
        .player-controls { display: flex; align-items: center; gap: 12px; padding: 12px 15px; background: #0f172a; border-top: 1px solid #1e293b; direction: ltr; }
        .play-pause-btn { background: none; border: none; color: white; cursor: pointer; padding: 0; display: flex; align-items: center; justify-content: center; }
        .play-pause-btn svg { width: 26px; height: 26px; fill: white; }
        
        .progress-container { flex: 1; height: 8px; background: #334155; border-radius: 4px; cursor: pointer; position: relative; overflow: hidden; }
        .progress-bar { position: absolute; left: 0; top: 0; height: 100%; background: var(--primary); width: 0%; pointer-events: none; border-radius: 4px; }
        .time-info { font-size: 12px; font-weight: 900; color: var(--text-muted); font-family: sans-serif; min-width: 85px; text-align: center; }

        .media-footer { padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; background: var(--card); }
        .media-name { font-size: 13px; font-weight: 700; color: var(--text-muted); max-width: 60%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; direction: ltr; text-align: left; }
        
        .save-btn { 
            background: var(--success); color: white; padding: 10px 18px; border-radius: 12px; 
            text-decoration: none; font-size: 14px; font-weight: 900; display: flex; align-items: center; gap: 6px;
            box-shadow: 0 4px 10px rgba(16, 185, 129, 0.3); transition: 0.2s; border: none; cursor: pointer;
        }
        .save-btn:active { transform: scale(0.95); }
    </style>
</head>
<body>

<svg style="width:0;height:0;position:absolute;" aria-hidden="true">
  <linearGradient id="brand-grad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#60a5fa" />
    <stop offset="100%" stop-color="#c084fc" />
  </linearGradient>
</svg>

<div class="container">
    <div class="brand-header">
        <svg class="logo-svg" viewBox="0 0 24 24">
            <path d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z"/>
        </svg>
        <h1 class="brand-title">مطور جبوري</h1>
    </div>

    <div class="main-card">
        <div class="input-wrapper">
            <input type="url" id="urlInput" class="input-box" placeholder="لصق الرابط هنا..." oninput="handleInput()" autocomplete="off">
            <svg class="icon-link" viewBox="0 0 24 24"><path d="M16.59 8.59L12 13.17 7.41 8.59 6 10l6 6 6-6z"/></svg>
        </div>

        <div class="warning-box" id="warningBox">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/></svg>
            <span>هذا المقطع طويل جداً، قد تستغرق المعالجة وقتاً أطول من المعتاد. يرجى الانتظار.</span>
        </div>

        <div class="editor-panel" id="editorPanel">
            <div class="editor-header">
                <div>البداية: <br><span id="lblStart">00:00</span></div>
                <div style="text-align:center;">المدة المحددة: <br><span id="lblDuration" style="color:#fff;">00:00</span></div>
                <div style="text-align:left;">النهاية: <br><span id="lblEnd">00:00</span></div>
            </div>
            
            <div class="slider-wrapper">
                <div class="slider-track"></div>
                <div class="slider-fill" id="sliderFill"></div>
                <input type="range" id="rangeStart" min="0" max="100" value="0" oninput="updateSliders('start')">
                <input type="range" id="rangeEnd" min="0" max="100" value="100" oninput="updateSliders('end')">
            </div>
        </div>

        <button class="main-btn" id="dlBtn" onclick="executeDownload()">
            <svg class="svg-icon" id="btnIcon" viewBox="0 0 24 24"><path d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z"/></svg>
            <span id="btnText">تحميل</span>
            <div class="loader" id="loader"></div>
        </button>
        
        <div id="statusBox" class="status-msg"></div>
    </div>

    <div class="section-title" id="galleryTitle" style="display:none;">
        <svg class="svg-icon" style="color:var(--primary);" viewBox="0 0 24 24"><path d="M4 6H2v14c0 1.1.9 2 2 2h14v-2H4V6zm16-4H8c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-8 12.5v-9l6 4.5-6 4.5z"/></svg>
        المكتبة
    </div>
    
    <div id="mediaGallery"></div>
</div>

<iframe id="downloadFrame" style="display:none;"></iframe>

<script>
    // تعديل ذكي: الرابط فارغ لكي يعمل التطبيق تلقائياً على أي دومين ترفعه عليه
    const API = ""; 
    let videoDuration = 0;
    let isTrimMode = false;

    window.onload = () => {
        fetch(`${API}/ping`).catch(()=>{});
        loadGallery();
        
        const params = new URLSearchParams(window.location.search);
        const sharedText = params.get('text') || params.get('url');
        if (sharedText) {
            document.getElementById('urlInput').value = sharedText;
            handleInput();
        }
    };

    function formatTime(seconds) {
        let m = Math.floor(seconds / 60); let s = Math.floor(seconds % 60);
        return (m < 10 ? '0'+m : m) + ':' + (s < 10 ? '0'+s : s);
    }

    async function handleInput() {
        const url = document.getElementById('urlInput').value.trim();
        const editor = document.getElementById('editorPanel');
        const warn = document.getElementById('warningBox');
        const status = document.getElementById('statusBox');
        
        editor.style.display = 'none'; warn.style.display = 'none'; status.innerHTML = ''; isTrimMode = false;

        if (url.includes('youtu.be') || url.includes('youtube.com')) {
            status.innerHTML = '<span style="color:var(--text-muted)">جاري قراءة المقطع...</span>';
            try {
                const res = await fetch(`${API}/info`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({url: url}) });
                const data = await res.json();
                status.innerHTML = '';
                
                if (data.success && data.duration > 0) {
                    videoDuration = data.duration; isTrimMode = true;
                    if (videoDuration > 600) warn.style.display = 'flex';

                    const rs = document.getElementById('rangeStart'); const re = document.getElementById('rangeEnd');
                    rs.max = videoDuration; re.max = videoDuration; rs.value = 0; re.value = videoDuration;
                    
                    editor.style.display = 'block'; updateSliders('init');
                }
            } catch (e) { status.innerHTML = ''; }
        }
    }

    function updateSliders(source) {
        const rs = document.getElementById('rangeStart'); const re = document.getElementById('rangeEnd');
        let s = parseInt(rs.value); let e = parseInt(re.value);
        
        if (e - s <= 1) { 
            if (source === 'start') { rs.value = e - 1; s = parseInt(rs.value); } 
            else { re.value = s + 1; e = parseInt(re.value); } 
        }

        document.getElementById('lblStart').innerText = formatTime(s);
        document.getElementById('lblEnd').innerText = formatTime(e);
        document.getElementById('lblDuration').innerText = formatTime(e - s);

        const fill = document.getElementById('sliderFill');
        const p1 = (s / videoDuration) * 100; const p2 = (e / videoDuration) * 100;
        fill.style.left = p1 + "%"; fill.style.width = (p2 - p1) + "%";
    }

    async function executeDownload() {
        const url = document.getElementById('urlInput').value.trim();
        if (!url) return;

        const btn = document.getElementById('dlBtn'); const loader = document.getElementById('loader');
        const text = document.getElementById('btnText'); const icon = document.getElementById('btnIcon');
        const status = document.getElementById('statusBox');

        btn.disabled = true; loader.style.display = 'block'; icon.style.display = 'none';
        text.innerText = 'جاري المعالجة...'; status.innerHTML = '';

        let payload = { url: url };
        if (isTrimMode) {
            const sVal = parseInt(document.getElementById('rangeStart').value);
            const eVal = parseInt(document.getElementById('rangeEnd').value);
            if (sVal > 0 || eVal < videoDuration) { payload.start = sVal; payload.end = eVal; }
        }

        try {
            const res = await fetch(`${API}/download`, { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
            const data = await res.json();
            
            if (data.success) {
                document.getElementById('urlInput').value = ''; 
                document.getElementById('editorPanel').style.display = 'none';
                document.getElementById('warningBox').style.display = 'none';
                
                status.innerHTML = '<span style="color:var(--success);"><svg class="svg-icon" style="vertical-align:middle;margin-left:5px;" viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>تم التحميل! تجده في المكتبة بالأسفل.</span>';
                
                loadGallery();
            } else {
                status.innerHTML = `<span style="color:var(--danger);"><svg class="svg-icon" style="vertical-align:middle;margin-left:5px;" viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm5 13.59L15.59 17 12 13.41 8.41 17 7 15.59 10.59 12 7 8.41 8.41 7 12 10.59 15.59 7 17 8.41 13.41 12 17 15.59z"/></svg>${data.message}</span>`;
            }
        } catch (e) {
            status.innerHTML = '<span style="color:var(--danger);">تعذر الاتصال بالخادم.</span>';
        } finally {
            btn.disabled = false; loader.style.display = 'none'; icon.style.display = 'block'; text.innerText = 'تحميل';
        }
    }

    function setupVideoPlayers() {
        document.querySelectorAll('.custom-player').forEach(player => {
            const video = player.querySelector('video');
            const playBtn = player.querySelector('.play-pause-btn');
            const progress = player.querySelector('.progress-bar');
            const progContainer = player.querySelector('.progress-container');
            const timeInfo = player.querySelector('.time-info');

            const playIcon = '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>';
            const pauseIcon = '<svg viewBox="0 0 24 24"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>';

            function togglePlay() {
                if (video.paused) {
                    document.querySelectorAll('video').forEach(v => { 
                        if (v !== video) { v.pause(); v.parentElement.querySelector('.play-pause-btn').innerHTML = playIcon; } 
                    });
                    video.play(); playBtn.innerHTML = pauseIcon;
                } else {
                    video.pause(); playBtn.innerHTML = playIcon;
                }
            }

            playBtn.onclick = togglePlay;
            video.onclick = togglePlay;

            video.ontimeupdate = () => {
                const percent = (video.currentTime / video.duration) * 100;
                progress.style.width = percent + '%';
                let cur = formatTime(video.currentTime);
                let dur = isNaN(video.duration) ? "00:00" : formatTime(video.duration);
                timeInfo.innerText = cur + ' / ' + dur;
            };

            progContainer.onclick = (e) => {
                const rect = progContainer.getBoundingClientRect();
                const pos = (e.clientX - rect.left) / rect.width;
                video.currentTime = pos * video.duration;
            };
        });
    }

    function triggerSave(filename) {
        document.getElementById('downloadFrame').src = `${API}/download_file/${encodeURIComponent(filename)}`;
    }

    async function loadGallery() {
        const container = document.getElementById('mediaGallery');
        const title = document.getElementById('galleryTitle');
        
        try {
            const res = await fetch(`${API}/videos`);
            const data = await res.json();
            container.innerHTML = '';
            
            if (data.videos.length > 0) {
                title.style.display = 'flex';
                data.videos.forEach(file => {
                    const url = `${API}/video_file/${encodeURIComponent(file)}`;
                    const isImage = file.match(/\.(jpg|jpeg|png|webp|gif)$/i);
                    const card = document.createElement('div');
                    card.className = 'media-card';
                    
                    let mediaHtml = isImage ? `<img src="${url}" alt="Media">` : `
                        <div class="custom-player">
                            <video src="${url}" preload="metadata"></video>
                            <div class="player-controls">
                                <button class="play-pause-btn"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></button>
                                <div class="progress-container"><div class="progress-bar"></div></div>
                                <div class="time-info">00:00 / 00:00</div>
                            </div>
                        </div>`;
                    
                    card.innerHTML = `
                        ${mediaHtml}
                        <div class="media-footer">
                            <div class="media-name">${file}</div>
                            <button class="save-btn" onclick="triggerSave('${file}')">
                                <svg class="svg-icon" style="width:18px;height:18px;" viewBox="0 0 24 24"><path d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z"/></svg>
                                حفظ
                            </button>
                        </div>`;
                    container.appendChild(card);
                });
                setupVideoPlayers();
            } else {
                title.style.display = 'none';
            }
        } catch (e) {
            console.error("Gallery Load Error");
        }
    }
</script>
</body>
</html>"""

# ==========================================
# مسارات الـ API (الواجهة الخلفية)
# ==========================================

@app.route('/')
def home():
    # إرجاع كود الواجهة مباشرة من المتغير
    return HTML_TEMPLATE

@app.route('/ping', methods=['GET'])
def ping():
    stats = load_stats()
    stats["active_sessions"] += 1
    save_stats(stats)
    check_and_send_weekly_report()
    return jsonify({"status": "active"})

@app.route('/info', methods=['POST'])
def get_video_info():
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not is_valid_url(url):
        return jsonify({'success': False, 'message': 'رابط غير صالح'}), 400

    ydl_opts = {'quiet': True, 'no_warnings': True, 'skip_download': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return jsonify({'success': True, 'duration': info.get('duration', 0)})
    except Exception:
        return jsonify({'success': False})

@app.route('/download', methods=['POST'])
def download():
    data = request.get_json()
    url = data.get('url', '').strip()
    start = data.get('start')
    end = data.get('end')
    
    if not is_valid_url(url):
        return jsonify({'success': False, 'message': 'عذراً، الرابط غير مدعوم أو يحتوي على أخطاء.'}), 400

    is_trim = start is not None and end is not None and float(end) > float(start)

    ydl_opts = {
        'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
    }

    if is_trim:
        ydl_opts['format'] = 'best'
        ydl_opts['external_downloader'] = 'ffmpeg'
        ydl_opts['external_downloader_args'] = {'ffmpeg_i': ['-ss', str(start), '-to', str(end)]}
    else:
        ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = os.path.basename(ydl.prepare_filename(info))
            
            stats = load_stats()
            stats["total_downloads"] += 1
            save_stats(stats)
            send_telegram_message(f"📥 <b>تم تحميل مقطع جديد!</b>\nالملف: <code>{filename}</code>")

            return jsonify({'success': True, 'filename': filename})
            
    except Exception as e:
        error_msg = str(e)
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            r = requests.get(url, stream=True, headers=headers, timeout=15)
            if r.status_code == 200:
                content_type = r.headers.get('content-type', '')
                ext = 'jpg' if 'image' in content_type else 'mp4'
                filename = f"Jbouri_Media_{os.urandom(4).hex()}.{ext}"
                filepath = os.path.join(DOWNLOAD_FOLDER, filename)
                
                with open(filepath, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                stats = load_stats()
                stats["total_downloads"] += 1
                save_stats(stats)
                send_telegram_message(f"📸 <b>تم تحميل محتوى مباشر (صورة/ستوري)!</b>")
                
                return jsonify({'success': True, 'filename': filename})
        except:
            pass
            
        return jsonify({'success': False, 'message': "فشل التحميل. تأكد أن الرابط عام وليس خاصاً."}), 500

@app.route('/videos')
def list_videos():
    if not os.path.exists(DOWNLOAD_FOLDER): 
        return jsonify({'videos': []})
        
    allowed_exts = ('.mp4', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.webp', '.gif')
    files = [f for f in os.listdir(DOWNLOAD_FOLDER) if f.lower().endswith(allowed_exts)]
    files.sort(key=lambda x: os.path.getmtime(os.path.join(DOWNLOAD_FOLDER, x)), reverse=True)
    return jsonify({'success': True, 'videos': files})

@app.route('/video_file/<path:filename>')
def serve_file(filename):
    return send_from_directory(DOWNLOAD_FOLDER, filename)

@app.route('/download_file/<path:filename>')
def force_download(filename):
    return send_from_directory(DOWNLOAD_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    print("==================================================")
    print("🚀 خادم [مطور جبوري] المدمج جاهز ويعمل بكفاءة عالية!")
    print("🌐 رابط التطبيق: http://127.0.0.1:5000")
    print("==================================================")
    app.run(host='0.0.0.0', port=5000, threaded=True)
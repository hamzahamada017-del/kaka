from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

# التصميم النهائي المنسق مع ميزة عرض ونسخ التوكن
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>R3B TEAM | ميزة البايو الطويل</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { 
            --main-pink: #ff4d8d; 
            --dark-bg: #0a0a0a;
            --glow: 0 0 20px rgba(255, 77, 141, 0.4);
        }
        body { 
            background-color: var(--dark-bg); 
            background: radial-gradient(circle, #1a020a 0%, #050505 100%);
            color: white; font-family: 'Cairo', sans-serif; 
            display: flex; align-items: center; justify-content: center;
            min-height: 100vh; margin: 0; padding: 15px;
        }
        .container { 
            width: 100%; max-width: 400px; background: rgba(10, 10, 10, 0.95);
            border: 2px dashed var(--main-pink); border-radius: 35px; 
            padding: 30px 20px; box-shadow: var(--glow); text-align: center;
        }
        h1 { font-size: 38px; color: #fff; text-shadow: 0 0 15px var(--main-pink); margin: 0; }
        .team-subtitle { color: var(--main-pink); font-size: 14px; margin-bottom: 25px; display: block; }
        
        .eat-link-card {
            display: block; background: #1a1a1a; color: #fff; padding: 12px;
            border-radius: 18px; text-decoration: none; margin-bottom: 25px;
            border: 1px solid #333; font-size: 14px; transition: 0.3s;
        }
        .eat-link-card span { color: var(--main-pink); font-weight: bold; text-decoration: underline; }

        input { 
            width: 100%; padding: 15px; box-sizing: border-box; background: #000;
            border: 1px solid var(--main-pink); border-radius: 15px; color: #fff;
            text-align: center; font-size: 15px; margin-bottom: 15px;
        }
        .btn-submit { 
            width: 100%; padding: 16px; background: var(--main-pink); border: none;
            border-radius: 20px; color: white; font-size: 18px; font-weight: bold;
            cursor: pointer; transition: 0.3s; box-shadow: 0 5px 20px rgba(255, 77, 141, 0.3);
        }

        /* تنسيق عرض التوكن ونسخه */
        .token-container {
            background: rgba(255, 255, 255, 0.05); border: 1px solid #444;
            border-radius: 15px; padding: 10px; margin-top: 15px; text-align: left;
        }
        .token-label { font-size: 11px; color: var(--main-pink); margin-bottom: 5px; display: block; text-align: right; }
        .token-value { 
            font-size: 10px; word-break: break-all; color: #aaa; 
            background: #000; padding: 8px; border-radius: 8px; display: block;
        }
        .copy-btn {
            background: #333; color: #fff; border: none; padding: 5px 12px;
            border-radius: 8px; font-size: 11px; cursor: pointer; margin-top: 8px; width: 100%;
        }
        .copy-btn:active { background: var(--main-pink); }

        .footer-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 30px; }
        .footer-btn { 
            background: #111; border: 1px solid #444; color: #fff;
            padding: 10px; border-radius: 15px; font-size: 11px; text-decoration: none;
        }
    </style>
    <script>
        function copyToken() {
            var tokenText = document.getElementById("tokenText").innerText;
            navigator.clipboard.writeText(tokenText).then(function() {
                alert("تم نسخ الـ Access Token بنجاح! ✅");
            });
        }
    </script>
</head>
<body>

<div class="container">
    <h1>R3B TEAM</h1>
    <span class="team-subtitle">[ 💞 EAT TOKEN: OUR ACCESS KEY 💞 ]</span>

    <a href="https://recompensas.pagostore.com/" target="_blank" class="eat-link-card">
        🔗 لجلب الـ EAT TOKEN <span>انقر هنا</span>
    </a>

    {% if not data %}
    <form method="POST" action="/fetch_token">
        <input type="text" name="eat_token" placeholder="ضع كود الـ EAT هنا... 💌" required>
        <button type="submit" class="btn-submit">تأكيد الدخول 💖</button>
    </form>
    {% else %}
    <div style="background: rgba(0, 255, 150, 0.1); border: 1px solid #00ff96; padding: 15px; border-radius: 15px; margin-bottom: 15px;">
        👤 اللاعب: <b style="color:#00ff96;">{{ data.nickname }}</b><br>
        🆔 الآيدي: <b>{{ data.game_uid }}</b>
    </div>

    <div class="token-container">
        <span class="token-label">Access Token المستخرج:</span>
        <code class="token-value" id="tokenText">{{ data.access_token }}</code>
        <button class="copy-btn" onclick="copyToken()">نسخ التوكن 📋</button>
    </div>
    
    <form method="POST" action="/update_bio" style="margin-top:20px;">
        <input type="hidden" name="token" value="{{ data.access_token }}">
        <input type="text" name="bio" placeholder="أدخل نص البايو الطويل هنا..." required>
        <button type="submit" class="btn-submit">تحديث البايو الآن 🎉</button>
    </form>
    {% endif %}

    {% if result %}
        <div style="margin-top:15px; padding:10px; border-radius:10px; background:rgba(255,77,141,0.1); border:1px solid var(--main-pink); font-size:14px;">
            {{ result }}
        </div>
    {% endif %}

    <div class="footer-grid">
        <a href="https://t.me/hamzavib" class="footer-btn">👑 CONTACT DEV</a>
        <a href="https://t.me/hamzachanel" class="footer-btn">📢 JOIN CHANNEL</a>
    </div>
</div>

</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/fetch_token", methods=["POST"])
def fetch_token():
    eat = request.form.get("eat_token")
    api_url = f"http://danger-access-token.vercel.app/eat-to-access?eat_token={eat}"
    try:
        response = requests.get(api_url, timeout=10)
        json_data = response.json()
        if json_data.get("success"):
            return render_template_string(HTML_TEMPLATE, data=json_data)
        return render_template_string(HTML_TEMPLATE, result="❌ الكود غير صحيح أو منتهي")
    except:
        return render_template_string(HTML_TEMPLATE, result="❌ فشل الاتصال بالسيرفر الخارجي")

@app.route("/update_bio", methods=["POST"])
def update_bio():
    token = request.form.get("token")
    bio = request.form.get("bio")
    update_url = f"https://danger-long-bio.vercel.app/update_bio?bio={bio}&access_token={token}"
    try:
        requests.get(update_url, timeout=10)
        return render_template_string(HTML_TEMPLATE, result="✅ مبروك! تم تحديث البايو بنجاح")
    except:
        return render_template_string(HTML_TEMPLATE, result="❌ حدث خطأ أثناء التحديث")

if __name__ == "__main__":
    app.run(debug=True)
    
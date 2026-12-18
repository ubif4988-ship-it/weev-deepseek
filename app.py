
import os
import requests
from flask import Flask, request, render_template_string

app = Flask(__name__)

API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")

history = []

HTML = """
<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
<title>Wave DeepSeek</title>
</head>
<body bgcolor="white" text="black">
<h3>DeepSeek Chat</h3>

<form method="POST">
<textarea name="prompt" rows="4" cols="35"></textarea><br>
<input type="submit" value="Отправить">
</form>

<form method="POST" action="/clear">
<input type="submit" value="Очистить">
</form>

<hr>
{% for role, message in messages %}
<table width="100%" border="1" cellpadding="6">
<tr><td>
<b>{{ role }}</b><br>
{{ message }}
</td></tr>
</table><br>
{% endfor %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    error = ""

    if request.method == "POST":
        prompt = request.form.get("prompt", "").strip()

        if prompt:
            history.append({"role": "user", "content": prompt})

            try:
                response = requests.post(
                    "https://api.deepseek.com/chat/completions",
                    headers={
                        "Authorization": "Bearer " + API_KEY,
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "deepseek-chat",
                        "messages": history[-20:],
                        "stream": False
                    },
                    timeout=90
                )

                response.raise_for_status()
                answer = response.json()["choices"][0]["message"]["content"]
                history.append({"role": "assistant", "content": answer})

            except Exception as e:
                history.pop()
                error = "Ошибка: " + str(e)

    return render_template_string(
        HTML + "<p style='color:red'>{{ error }}</p>",
        messages=[
            ("Вы" if m["role"] == "user" else "DeepSeek", m["content"])
            for m in history
        ],
        error=error
    )

@app.route("/clear", methods=["POST"])
def clear():
    history.clear()
    return '<meta http-equiv="refresh" content="0;url=/">'

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))

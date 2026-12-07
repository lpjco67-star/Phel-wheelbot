from flask import Flask, jsonify, send_from_directory
import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime, timezone

app = Flask(__name__, static_folder="static")

URL = "https://spinlytics.com/en/stats/wheelbet/results/"

@app.get("/")
def home():
    return send_from_directory("static", "index.html")

@app.get("/api/results")
def results():
    try:
        r = requests.get(
            URL,
            timeout=20,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        r.raise_for_status()

        s = BeautifulSoup(r.text, "html.parser")
        out = []

        for tr in s.select("tr"):
            c = [x.get_text(" ", strip=True) for x in tr.select("td")]

            if len(c) >= 2 and re.fullmatch(
                r"00|0|[1-9]|[12]\d|3[0-6]", c[1]
            ):
                out.append({"time": c[0], "number": c[1]})

        if not out:
            return jsonify(
                ok=False,
                error="Aucun résultat lisible : la page a peut-être changé.",
                results=[]
            ), 502

        return jsonify(
            ok=True,
            updated_at=datetime.now(timezone.utc).isoformat(),
            results=out[:100]
        )

    except Exception as e:
        return jsonify(ok=False, error=str(e), results=[]), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

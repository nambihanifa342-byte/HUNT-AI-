import os, requests
from flask import Flask, request, render_template_string
app = Flask(__name__)
HTML = """
<h1>HUNT AI</h1>
<form><input name=q value="{{q}}"><button>Search</button></form>
{% if ai %}<h2>AI Overview</h2><p>{{ai}}</p>{% endif %}
{% for r in results %}<h3><a href="{{r.link}}">{{r.title}}</a></h3><p>{{r.snippet}}</p>{% endfor %}
"""
@app.route("/")
def home():
    q = request.args.get("q","")
    results=[]; ai=""
    if q:
        try:
            d = requests.get("https://html.duckduckgo.com/html/", params={"q":q}, headers={"User-Agent":"Mozilla/5.0"}, timeout=15).text
            from bs4 import BeautifulSoup
            s = BeautifulSoup(d,"html.parser")
            for a in s.select(".result__a")[:5]:
                results.append({"title":a.get_text(),"link":a.get("href"),"snippet":""})
        except Exception as e:
            print("search error",e)
        try:
            k=os.environ.get("GEMINI_API_KEY")
            if k:
                url=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={k}"
                r=requests.post(url, json={"contents":[{"parts":[{"text":f"You are HUNT AI, built by Kadeen Hunt. Answer briefly for a search engine AI Overview: {q}"}]}]}, timeout=20)
                print("Gemini status:", r.status_code)
                ai=r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print("Gemini error:",e)
            ai=""
    return render_template_string(HTML, q=q, results=results, ai=ai)
if __name__=="__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

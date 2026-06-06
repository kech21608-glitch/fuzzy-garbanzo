from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)

def extract_match_info(url):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    try:
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        page_text = soup.get_text()
        
        info = {}
        
        vs_match = re.search(r'/([^/]+)-vs-([^/]+)', url, re.I)
        if vs_match:
            info["team1"] = vs_match.group(1).replace('-', ' ').strip()
            info["team2"] = vs_match.group(2).replace('-', ' ').strip()
        else:
            info["team1"] = "الفريق الأول"
            info["team2"] = "الفريق الثاني"
        
        time_match = re.search(r'وقت المباراة\s+([0-9:]+)\s*([صم])', page_text)
        if time_match:
            info["time"] = f"{time_match.group(1)} {time_match.group(2)}اءً"
        else:
            info["time"] = "وقت غير محدد"
        
        date_match = re.search(r'تاريخ المباراة\s+([^\n]+)', page_text)
        if date_match:
            info["date"] = date_match.group(1).strip()
        else:
            info["date"] = "تاريخ غير محدد"
        
        stadium_match = re.search(r'ملعب\s+المباراة\s+([^\n]+)', page_text)
        if stadium_match:
            info["stadium"] = stadium_match.group(1).strip()
        else:
            info["stadium"] = "ملعب غير محدد"
        
        channel_match = re.search(r'القناة\s+([^\n]+)', page_text)
        if channel_match:
            info["channel"] = channel_match.group(1).strip()
        else:
            info["channel"] = "قناة غير محددة"
        
        return info
    except Exception as e:
        raise Exception(str(e))

def fix_url(raw_url):
    raw_url = raw_url.strip()
    if not raw_url.startswith('http'):
        raw_url = 'https://' + raw_url
    return raw_url

@app.route('/')
def home():
    return jsonify({
        "status": "ok",
        "message": "API يعمل",
        "usage": "GET /?url=رابط_المباراة"
    })

@app.route('/', methods=['GET'])
def match_info():
    match_url = request.args.get('url')
    
    if not match_url:
        return jsonify({
            "success": False,
            "error": "الرجاء إدخال رابط المباراة",
            "example": "/?url=https://www.ysscores.com/ar/match/78601366/Asswehly-SC-vs-Al-Nasr-SC"
        })
    
    try:
        url = fix_url(match_url)
        info = extract_match_info(url)
        return jsonify({
            "success": True,
            "data": info
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        })

if __name__ == '__main__':
    app.run()
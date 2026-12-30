from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import os, json, sqlite3, datetime, urllib.parse, urllib.request

ROOT=Path(__file__).parent
DB=ROOT/"trends.db"
app=FastAPI(title="Trend Radar India")

def init_db():
    with sqlite3.connect(DB) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS scans
        (id INTEGER PRIMARY KEY, scanned_at TEXT, topic TEXT, source TEXT, score INTEGER, url TEXT, details TEXT)""")
init_db()

def google_trends():
    # Optional dependency; pytrends is unofficial and Google may rate-limit it.
    try:
        from pytrends.request import TrendReq
        pt=TrendReq(hl="en-IN", tz=330, timeout=(10,25))
        df=pt.trending_searches(pn="india")
        rows=[]
        for term in df[0].head(20).tolist():
            term=str(term)
            rows.append({"topic":term,"source":"Google Trends India","score":65,
              "url":"https://trends.google.com/trends/explore?geo=IN&q="+urllib.parse.quote(term),
              "details":"India trending search. Popularity score is a discovery heuristic, not Instagram reach."})
        return rows
    except Exception:
        return []

def youtube_trends():
    key=os.getenv("YOUTUBE_API_KEY")
    if not key: return []
    try:
        q=urllib.parse.urlencode({"part":"snippet","chart":"mostPopular","regionCode":"IN","maxResults":20,"key":key})
        with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/videos?"+q,timeout=15) as r:
            data=json.loads(r.read().decode())
        rows=[]
        for v in data.get("items",[]):
            s=v.get("snippet",{}); stats=v.get("statistics",{})
            title=s.get("title","")
            views=int(stats.get("viewCount",0))
            rows.append({"topic":title,"source":"YouTube India","score":min(99, min(90, int(views/100000)+35)),
              "url":"https://www.youtube.com/watch?v="+v["id"],
              "details":f"Public YouTube views: {views:,}. YouTube video, not necessarily a Short."})
        return rows
    except Exception:
        return []

def save(rows):
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with sqlite3.connect(DB) as c:
        for x in rows:
            c.execute("INSERT INTO scans(scanned_at,topic,source,score,url,details) VALUES(?,?,?,?,?,?)",
                      (now,x["topic"],x["source"],x["score"],x["url"],x["details"]))

@app.get("/api/scan")
def scan():
    rows=google_trends()+youtube_trends()
    if not rows:
        rows=[{"topic":"Panchayat edits","source":"Starter example","score":0,
               "url":"https://www.instagram.com/explore/tags/panchayat/",
               "details":"Example discovery link only. Connect an accessible source to populate live trends."}]
    save(rows)
    return {"scanned_at":datetime.datetime.now().isoformat(),"items":rows,
            "note":"Instagram does not offer unrestricted public Reel search. Instagram links below are discovery searches, not verified top-reel rankings."}

@app.get("/api/history")
def history():
    with sqlite3.connect(DB) as c:
        c.row_factory=sqlite3.Row
        rows=c.execute("SELECT scanned_at,topic,source,score,url,details FROM scans ORDER BY id DESC LIMIT 100").fetchall()
    return [dict(x) for x in rows]

@app.get("/",response_class=HTMLResponse)
def home():
    return (ROOT/"static"/"index.html").read_text()

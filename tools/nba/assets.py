"""List the NBA France campaign highlight videos (newest first).
Reads the campaign Notion rules page, extracts clipro.tv player links, resolves each
through the clipro public API, and probes the size of each MP4.
Usage: python3 assets.py out.json
Output: [{"title", "url", "w", "h", "dur", "job"}] in page order (newest games first).
"""
import json, re, subprocess, sys, urllib.parse, urllib.request

PAGE = "4220395e-47eb-8198-a4cb-fef76dc87d3a"
HOSTS = ["https://app.notion.com", "https://www.notion.so"]
API = "https://prod-eus2.clipro.tv/api/download/public/player/?publishjobid="


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def page_text():
    for host in HOSTS:
        try:
            out, cursor, n = [], {"stack": []}, 0
            while True:
                d = post(f"{host}/api/v3/loadPageChunk",
                         {"pageId": PAGE, "limit": 100, "cursor": cursor, "chunkNumber": n, "verticalColumns": False})
                out.append(json.dumps(d, ensure_ascii=False))
                cursor = d.get("cursor") or {}
                n += 1
                if not cursor.get("stack") or n > 30:
                    break
            return "".join(out)
        except Exception as e:  # try next host
            print("notion", host, "failed:", e, file=sys.stderr)
    raise SystemExit("Notion page unreachable")


def main():
    txt = page_text()
    jobs = []
    for m in re.finditer(r"clipro\.tv/player\?publishJobID=([A-Za-z0-9+/=%]+)", txt):
        j = urllib.parse.unquote(m.group(1))
        if j not in jobs:
            jobs.append(j)
    res = []
    for j in jobs:
        try:
            d = json.load(urllib.request.urlopen(API + urllib.parse.quote(j, safe=""), timeout=60))
            url, title = d.get("contentUrl"), d.get("contentTitle", "")
            p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=width,height:format=duration", "-of", "json", url],
                               capture_output=True, text=True, timeout=60)
            pj = json.loads(p.stdout or "{}")
            st = (pj.get("streams") or [{}])[0]
            res.append({"title": title, "url": url, "w": st.get("width"), "h": st.get("height"),
                        "dur": round(float(pj.get("format", {}).get("duration", 0) or 0)), "job": j})
            print(f'{st.get("width")}x{st.get("height")} {title}', file=sys.stderr)
        except Exception as e:
            print("clipro failed", j, e, file=sys.stderr)
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    print(len(res), "assets")


main()

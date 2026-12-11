#!/usr/bin/env python3
"""Données NBA de la nuit, gratuites : API publique d'ESPN, lue depuis le terminal avec curl
(marche depuis la machine des tâches, testé le 11/12/2026 ; mêmes chiffres que les feuilles de match ESPN).

Usage : python3 tools/nba/espn.py AAAAMMJJ [sortie.json]
  AAAAMMJJ = le jour US des matchs : la nuit du 10 au 11 déc. (heure de Paris) = 20261210.
Écrit (et affiche en bref) :
  games   : chaque match (Final / Final/OT, score, quart-temps, meilleurs marqueurs, abréviations de build_recap.py)
  players : la ligne de stats de chaque joueur (min, pts, rbds, pds, int, contres, tirs, 3 pts, lancers ; DNP + raison)
  top     : les meilleurs marqueurs de la nuit (égalités comprises)
  french  : les Français trouvés (liste de ORIGINAUX.md), qui ont joué ou non
  tonight : les matchs du jour US suivant (ce soir et cette nuit), heure de Paris
Seulement les matchs « Final » ont des feuilles de match. Si l'API ne répond pas : Firecrawl (ORIGINAUX.md, « Données »).
"""
import json, re, subprocess, sys, unicodedata
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

API = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
ABBR = {"GS": "GSW", "NO": "NOP", "NY": "NYK", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}   # ESPN -> build_recap.py
FRENCH = ["Wembanyama", "Risacher", "Sarr", "Coulibaly", "Gobert", "Salaun", "Diabate", "Essengue", "Killian Hayes",
          "Batum", "Yabusele", "Cissoko", "Dieng", "Beringer", "Traore", "Diawara", "Raynaud", "Rupert", "Maledon",
          "Fournier", "Dadiet", "Ajinca", "Batcho", "Ntilikina", "Doumbouya", "Fofana", "Penda"]
PARIS = ZoneInfo("Europe/Paris")


def get(url):
    out = subprocess.run(["curl", "-s", "-m", "30", "--fail", url], capture_output=True, check=True).stdout
    return json.loads(out)


def plain(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def is_french(name):
    n = plain(name)
    return any(re.search(r"\b" + re.escape(f) + r"\b", n) for f in FRENCH)


def ab(a):
    return ABBR.get(a, a)


def num(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


def main():
    day = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    sb = get(f"{API}/scoreboard?dates={day}")
    games, players = [], []
    for e in sb.get("events", []):
        c = e["competitions"][0]
        st = e["status"]["type"]
        g = {"id": e["id"], "status": st.get("detail"), "final": bool(st.get("completed")), "teams": {}}
        for t in c["competitors"]:
            side = t["homeAway"]
            lead = {}
            for L in t.get("leaders", []):
                if L.get("leaders"):
                    a = L["leaders"][0]
                    lead[L["name"]] = f"{a['athlete']['displayName']} {a['displayValue']}"
            g["teams"][side] = {"abbr": ab(t["team"]["abbreviation"]), "name": t["team"]["shortDisplayName"],
                                "score": num(t.get("score")), "winner": t.get("winner"),
                                "periods": [num(p.get("value")) for p in t.get("linescores", [])],
                                "record": (t.get("records") or [{}])[0].get("summary"), "leaders": lead}
        games.append(g)
        if not g["final"]:
            continue
        sm = get(f"{API}/summary?event={e['id']}")
        for t in sm.get("boxscore", {}).get("players", []):
            st0 = t["statistics"][0]
            keys = st0["keys"]
            for a in st0["athletes"]:
                s = dict(zip(keys, a.get("stats") or []))
                p = {"name": a["athlete"]["displayName"], "team": ab(t["team"]["abbreviation"]), "game": e["id"],
                     "dnp": bool(a.get("didNotPlay")) or not s, "reason": a.get("reason"),
                     "min": num(s.get("minutes")), "pts": num(s.get("points")), "reb": num(s.get("rebounds")),
                     "ast": num(s.get("assists")), "stl": num(s.get("steals")), "blk": num(s.get("blocks")),
                     "fg": s.get("fieldGoalsMade-fieldGoalsAttempted"),
                     "fg3": s.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted"),
                     "ft": s.get("freeThrowsMade-freeThrowsAttempted")}
                players.append(p)
    played = [p for p in players if not p["dnp"] and p["pts"] is not None]
    played.sort(key=lambda p: -p["pts"])
    cut = played[2]["pts"] if len(played) >= 3 else 0
    top = [p for p in played if p["pts"] >= cut][:6]
    french = [p for p in players if is_french(p["name"])]
    french.sort(key=lambda p: (p["dnp"], -(p["pts"] or 0)))
    nxt = (datetime.strptime(day, "%Y%m%d") + timedelta(days=1)).strftime("%Y%m%d")
    tonight = []
    for e in get(f"{API}/scoreboard?dates={nxt}").get("events", []):
        c = e["competitions"][0]
        when = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(PARIS)
        teams = {t["homeAway"]: ab(t["team"]["abbreviation"]) for t in c["competitors"]}
        tonight.append({"paris": when.strftime("%a %d/%m %Hh%M"), "time": f"{when.hour}h{when.minute:02d}",
                        "away": teams.get("away"), "home": teams.get("home"), "name": e.get("name"),
                        "neutre": c.get("neutralSite"), "lieu": (c.get("venue") or {}).get("fullName"),
                        "status": e["status"]["type"].get("detail")})
    res = {"jour_us": day, "source": f"{API}/scoreboard?dates={day} + summary?event=…",
           "games": games, "top": top, "french": french, "tonight": tonight, "players": players}
    if out:
        json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    for g in games:
        a, h = g["teams"]["away"], g["teams"]["home"]
        print(f"{g['status']:9} {a['abbr']} {a['score']} @ {h['abbr']} {h['score']}  "
              f"q-t {a['periods']} / {h['periods']}  | {a['leaders'].get('points')} ; {h['leaders'].get('points')}")
    print("TOP :", ", ".join(f"{p['name']} {p['pts']} ({p['team']})" for p in top))
    print("FRANÇAIS :")
    for p in french:
        print("  ", p["name"], p["team"], "DNP " + str(p["reason"]) if p["dnp"] else
              f"{p['min']} min, {p['pts']} pts, {p['reb']} rbds, {p['ast']} pds, {p['stl']} int, {p['blk']} contres, tirs {p['fg']}, 3 pts {p['fg3']}")
    print("CE SOIR / CETTE NUIT (Paris) :", "; ".join(f"{t['paris']} {t['away']} @ {t['home']}" for t in tonight) or "aucun match")


if __name__ == "__main__":
    main()

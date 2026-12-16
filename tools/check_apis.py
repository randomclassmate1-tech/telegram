"""تست سرویس‌ها و چاپ خطای دقیق هرکدام. روی همان سروری اجرا کنید که ربات اجرا می‌شود:
    python tools/check_apis.py
"""
import json
import os
import urllib.error
import urllib.request
from datetime import date


def check(name, url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "classbot/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            body = json.loads(r.read())
            err = body.get("errors") if isinstance(body, dict) else None
            print(f"{'❌' if err else '✅'} {name}: {r.status}", err or "")
            if "results" in body:
                print("   تعداد بازی:", body["results"])
                seen = {}
                for it in body.get("response") or []:
                    lg = it.get("league") or {}
                    k = (lg.get("id"), lg.get("name"), lg.get("country"))
                    seen[k] = seen.get(k, 0) + 1
                for (lid, lname, country), n in sorted(seen.items(), key=lambda x: -x[1])[:40]:
                    print(f"   {lid} | {lname} ({country}): {n}")
    except urllib.error.HTTPError as e:
        print(f"❌ {name}: {e.code}", e.read()[:300].decode("utf-8", "replace"))
    except Exception as e:  # noqa: BLE001
        print(f"❌ {name}: {e}")


check("Open-Meteo", "https://api.open-meteo.com/v1/forecast?latitude=35.69&longitude=51.39&current=temperature_2m")
check("MET Norway", "https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=35.69&lon=51.39")
raw = ",".join(os.getenv(n, "") for n in ["APIFOOTBALL_KEY"] + [f"APIFOOTBALL_KEY{i}" for i in range(2, 6)])
keys = list(dict.fromkeys(k.strip() for k in raw.split(",") if k.strip()))
for i, key in enumerate(keys, 1):
    check(f"API-Football توکن {i}", f"https://v3.football.api-sports.io/fixtures?date={date.today()}&timezone=Asia/Tehran",
          {"x-apisports-key": key})
if not keys:
    print("⚠️ APIFOOTBALL_KEY تنظیم نشده")
key = os.getenv("FOOTBALL_API_KEY", "").strip()
if key:
    check("football-data", "https://api.football-data.org/v4/matches", {"X-Auth-Token": key})
else:
    print("⚠️ FOOTBALL_API_KEY تنظیم نشده")

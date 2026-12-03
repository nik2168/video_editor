"""Search Wikimedia Commons audio (public API, no key) and print title, licence, size, and direct URL for each hit."""
import json, sys, urllib.parse, urllib.request
API = "https://commons.wikimedia.org/w/api.php"
def get(params):
    q = urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": "giant-light-sfx-search/1.0 (research)"})
    return json.load(urllib.request.urlopen(req, timeout=30))
for term in sys.argv[1:]:
    r = get({"action": "query", "list": "search", "srsearch": f"{term} filetype:audio", "srnamespace": 6, "srlimit": 6})
    hits = [h["title"] for h in r.get("query", {}).get("search", [])]
    if not hits: print(f"## {term}: none"); continue
    info = get({"action": "query", "titles": "|".join(hits), "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiextmetadatafilter": "License|LicenseShortName|Artist"})
    print(f"## {term}")
    for p in info["query"]["pages"].values():
        ii = (p.get("imageinfo") or [{}])[0]; em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "?"); art = em.get("Artist", {}).get("value", "?")
        art = art.replace("<", " <")[:60]
        print(f"  {p['title']} | {ii.get('mime','?')} | {ii.get('size',0)//1024} KB | {lic} | {art} | {ii.get('url','')}")

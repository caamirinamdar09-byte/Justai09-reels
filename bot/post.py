"""Posts the next queued reel to Instagram with the official API (Instagram login)."""
import json, os, pathlib, subprocess, sys, time, urllib.parse, urllib.request, urllib.error
G="https://graph.instagram.com"; V=G+"/v25.0"; ACCOUNT="justai09"; REPO=os.environ["GITHUB_REPOSITORY"]; SHA=os.environ["GITHUB_SHA"]
S=pathlib.Path("state"); S.mkdir(exist_ok=True); LOG=S/"posted.json"; ENC=S/"token.enc"; DRY=os.environ.get("DRY_RUN")=="true"
posted=json.loads(LOG.read_text()) if LOG.exists() else []
def call(url,data=None):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url,data=urllib.parse.urlencode(data).encode() if data else None),timeout=90))
    except urllib.error.HTTPError as e: raise RuntimeError(f"Instagram said {e.code}: {json.loads(e.read() or b'{}').get('error',{}).get('message')}")
q=[d for d in sorted(pathlib.Path("queue").iterdir()) if d.is_dir() and (d/"final.mp4").exists() and d.name not in {p["reel"] for p in posted}]
print(f"{len(q)} reel(s) waiting")
if not q: sys.exit(0)
d=q[0]; cap=json.loads((d/"meta.json").read_text())["caption"]
urls=[f"https://raw.githubusercontent.com/{REPO}/{SHA}/queue/{d.name}/final.mp4",f"https://cdn.jsdelivr.net/gh/{REPO}@{SHA}/queue/{d.name}/final.mp4"]
key=os.environ.get("IG_TOKEN","").strip()
if DRY or not key:
    for u in urls:
        try: r=urllib.request.urlopen(urllib.request.Request(u,method="HEAD"),timeout=60); print("link ok",r.status,r.headers.get("content-type"),r.headers.get("content-length"),u)
        except Exception as e: print("link problem",e,u)
    print("Next up:",d.name,"\n"+cap); print("Dry run, nothing posted." if DRY else "::error::IG_TOKEN secret is missing, nothing posted."); sys.exit(0 if DRY else 1)
def crypt(args,data): return subprocess.run(["openssl","enc","-aes-256-cbc","-pbkdf2","-iter","300000","-pass","env:IG_TOKEN",*args],input=data,capture_output=True)
tok=key
if ENC.exists():                                       # renewed token, stored encrypted with the original one
    r=crypt(["-d","-a"],ENC.read_bytes())
    if r.returncode==0 and r.stdout: tok=r.stdout.decode().strip()
print("::add-mask::"+tok)
me=call(f"{G}/me?"+urllib.parse.urlencode({"fields":"user_id,username","access_token":tok}))
if me["username"]!=ACCOUNT: sys.exit("Token belongs to another account, stopping.")
try:
    new=call(f"{G}/refresh_access_token?"+urllib.parse.urlencode({"grant_type":"ig_refresh_token","access_token":tok}))["access_token"]; print("::add-mask::"+new); ENC.write_bytes(crypt(["-e","-a","-salt"],new.encode()).stdout); tok=new
except RuntimeError as e: print("token renewal skipped:",e)
cid=None
for u in urls:
    c=call(f"{V}/{me['user_id']}/media",{"media_type":"REELS","video_url":u,"caption":cap,"share_to_feed":"true","access_token":tok})["id"]
    for _ in range(40):
        st=call(f"{V}/{c}?"+urllib.parse.urlencode({"fields":"status_code,status","access_token":tok}))
        if st["status_code"]!="IN_PROGRESS": break
        time.sleep(15)
    print(st.get("status_code"),st.get("status"))
    if st["status_code"]=="FINISHED": cid=c; break
if not cid: sys.exit("Instagram could not process the video, nothing posted.")
mid=call(f"{V}/{me['user_id']}/media_publish",{"creation_id":cid,"access_token":tok})["id"]
posted.append({"reel":d.name,"media_id":mid,"at":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())}); LOG.write_text(json.dumps(posted,indent=1)); print("POSTED",d.name)

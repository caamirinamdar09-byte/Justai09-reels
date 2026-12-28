"""Adds the voice to any queued reel that has video.mp4 but no final.mp4. Runs on GitHub Actions."""
import json, pathlib, subprocess, sys, urllib.request
import numpy as np
SR = 48000
def pcm(path):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(path),"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,"f4").astype(float)
def stereo(path):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(path),"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,"f4").reshape(-1,2).astype(float)
def build(d):
    m = json.loads((d/"meta.json").read_text()); v = d/"voice.mp3"
    if not v.exists():
        urllib.request.urlretrieve(m["voice_url"], v)
    raw, bed = pcm(v), stereo(d/"bed.m4a"); n = int(m["duration"]*SR)
    bed = np.pad(bed[:n], ((0, max(0, n-len(bed))), (0, 0))); out = np.zeros(n)
    for a, b, q in m["segments"]:                     # source start, source end, place on timeline
        s = raw[int(a*SR):int(b*SR)].copy(); k = min(int(.012*SR), len(s)//3); s[:k] *= np.linspace(0,1,k); k = min(int(.05*SR), len(s)//3); s[-k:] *= np.linspace(1,0,k)
        i = int(q*SR); s = s[:max(0, n-i)]; out[i:i+len(s)] += s
    on = np.abs(out) > .02
    out *= .13/np.sqrt(np.mean(out[on]**2)); out = np.tanh(out*1.3)/1.3
    db = lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
    talk = np.zeros(n, bool)
    for a, b, q in m["segments"]: talk[int(q*SR):int((q+b-a)*SR)] = True
    gap = db(out[talk]) - db(bed[talk].mean(1))
    if gap < 11: bed *= 10**((gap-11)/20)             # keep the voice clearly above the music
    y = np.tanh((out[:,None]+bed)*1.1); y /= np.abs(y).max()/.9
    (y.astype("f4")).tofile("/tmp/mix.f32")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(d/"video.mp4"),"-f","f32le","-ar",str(SR),"-ac","2","-i","/tmp/mix.f32","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-af","loudnorm=I=-14:TP=-1.2","-ar",str(SR),"-movflags","+faststart","-shortest",str(d/"final.mp4")],check=True)
    print(f"built {d.name}: voice was {gap:.1f} dB above music before balancing, {len(raw)/SR:.1f}s of voice")
    (d/"video.mp4").unlink(); (d/"bed.m4a").unlink()
bad = 0
for d in sorted(pathlib.Path("queue").iterdir()):
    if d.is_dir() and (d/"video.mp4").exists():
        try: build(d)
        except Exception as e: bad = 1; print("FAILED", d.name, e)
sys.exit(bad)

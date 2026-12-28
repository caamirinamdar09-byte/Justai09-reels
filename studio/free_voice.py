"""Free Hindi voice, used only when ElevenLabs credits run out.
python3 free_voice.py <reel>   reads reels/<reel>/lines.json: [["Hindi line", pause_after_seconds], ...]
Writes voice.mp3 and prints [start, end] of each line for timeline.json."""
import json,sys,pathlib,subprocess,urllib.request,numpy as np
O=pathlib.Path(__file__).resolve().parent/'reels'/sys.argv[1];C=pathlib.Path('/tmp/kokoro');C.mkdir(exist_ok=True)
for f in('kokoro-v1.0.onnx','voices-v1.0.bin'):
    if not (C/f).exists():urllib.request.urlretrieve('https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+f,C/f)
from kokoro_onnx import Kokoro   # pip install kokoro-onnx
k=Kokoro(str(C/'kokoro-v1.0.onnx'),str(C/'voices-v1.0.bin'));o=[];t=0;sr=24000
for s,g in json.load(open(O/'lines.json')):
    a,sr=k.create(s,voice='hm_omega',speed=.95,lang='hi');print([round(t,2),round(t+len(a)/sr,2)],s);o+=[a,np.zeros(int(sr*g))];t+=len(a)/sr+g
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-b:a','160k',str(O/'voice.mp3')],input=np.concatenate(o).astype('f4').tobytes(),check=True)

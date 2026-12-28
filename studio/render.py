"""python3 render.py <reel> stills 0.5 3 ...   |   python3 render.py <reel> video"""
import sys,json,base64,subprocess,pathlib,glob
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent;r,mode,*a=sys.argv[1:];O=H/'reels'/r;T=json.load(open(O/'timeline.json'));N=round(T['S'][-1]*30)
CH=next((p for p in('/usr/bin/google-chrome','/usr/bin/chromium') if pathlib.Path(p).exists()),None)
def run(fn):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=CH,args=['--allow-file-access-from-files']);g=b.new_page();g.on('pageerror',lambda e:print('ERR',e,flush=True));g.goto(f'file://{H}/stage.html?r={r}');g.evaluate('o=>init(o)',T);fn(lambda f:base64.b64decode(g.evaluate('f=>shot(f)',f).split(',')[1]));b.close()
if mode=='stills':
    out=pathlib.Path('/tmp/stills');out.mkdir(exist_ok=True);[x.unlink() for x in out.glob('*')]
    run(lambda g:[(out/f'{float(t):06.2f}.jpg').write_bytes(g(int(float(t)*30))) for t in a]);subprocess.run(['montage',*sorted(glob.glob('/tmp/stills/*.jpg')),'-resize','300x','-tile','7x','-geometry','+5+5','/tmp/sheet.jpg'])
elif mode=='part':
    z0,z1,o=int(a[0]),int(a[1]),a[2];ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    run(lambda g:[ff.stdin.write(g(f)) for f in range(z0,z1)]);ff.stdin.close();assert ff.wait()==0
else:
    m=N//2;ps=[subprocess.Popen([sys.executable,__file__,r,'part',str(x),str(y),f'/tmp/{r}_{i}.mp4']) for i,(x,y) in enumerate(((0,m),(m,N)))];assert all(p.wait()==0 for p in ps)
    open('/tmp/l.txt','w').write(''.join(f"file /tmp/{r}_{i}.mp4\n" for i in(0,1)));subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/l.txt','-c:v','libx264','-crf','22','-preset','medium','-maxrate','4200k','-bufsize','8400k','-pix_fmt','yuv420p',str(O/'video.mp4')],check=True);print('video',N/30,'s')

"""Run with the path to games/pebble-trouble as argument."""
import csv, io, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from web import pebble_web as game
script=(root/'animation/script.fountain').read_text()
lines={}
with open('dialogue.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['id','speaker','text','planned_file'])
    for who,words,key in re.findall(r'^(ADAM|EVE)\n(.+?) \[\[line: (.*?)\]\]',script,re.M):
        assert key not in lines
        lines[key]=(who,words)
        w.writerow([key,who,words,'audio/'+key+'.wav'])
print(len(lines), 'lines', len(re.findall(r'\[\[beat:',script)), 'beats')
html=(root/'web/index.html').read_text()
html=re.sub('<script src=.*?</script>','',html).replace('boot();','''web = {new_game: startLocal, act: playLocal};
$("loading").hidden=true; $("game").hidden=false; $("newGame").disabled=false;
$("board").value="apprentice"; $("seed").value=5; newGame();''')
shots=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=sys.argv[2] if len(sys.argv)>2 else None)
    page=browser.new_page(viewport={'width':1100,'height':1300},device_scale_factor=2)
    page.expose_function('startLocal',game.new_game)
    page.expose_function('playLocal',game.act)
    # Convert the two synchronous Pyodide calls to await local Python.
    page.set_content(html.replace('function newGame()', 'async function newGame()').replace('function act(', 'async function act(').replace('JSON.parse(seed','JSON.parse(await (seed').replace('value));\n  $("result")','value)));\n  $("result")').replace('JSON.parse(version','JSON.parse(await (version').replace('node, version));','node, version)));'))
    page.wait_for_selector('[data-load=A]',timeout=3000)
    for sel,cost in zip(['[data-load=A]','[data-load=B]','[data-act=compute]','[data-act=inspect]',None],[0,1,2,3,5]):
        assert page.inner_text('#coins')==str(cost)
        if sel:
            b=page.locator(sel).bounding_box()
            target=(b['x']+b['width']*.65,b['y']+b['height']*.66)
        shots.append((Image.open(io.BytesIO(page.screenshot())).convert('RGB'),target))
        print(target,page.inner_text('#msg'))
        if sel:
            page.click(sel)
            page.wait_for_function('n=>document.querySelector("#coins").innerText==n',arg=cost+(2 if 'inspect' in sel else 1),timeout=3000)
    assert 'REJECTS' in page.inner_text('#msg')
    browser.close()
shots[-1][0].resize((770,910)).save('check.png')
from timing import clicks,cues
import textwrap
def font(size,bold=False):
    return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def point(x,y):
    return (int(32+(x-20)*1.75),int(458+(y-749)*1.75))
frames=[]
for pic,target in shots:
    canvas=Image.new('RGB',(1920,1080),'#142336')
    d=ImageDraw.Draw(canvas)
    d.text((48,58),'PEBBLE TROUBLE',font=font(40,True),fill='#ffcf6a')
    d.text((48,141),'The apprentice’s\nboard',font=font(40,True),spacing=6,fill='white')
    d.line((48,304,424,304),fill='#537088',width=3)
    d.text((48,334),'Seed 5',font=font(38),fill='#b7dbea')
    def panel(box,xy,w):
        crop=pic.crop(tuple(int(2*v) for v in box))
        canvas.paste(crop.resize((w,round(w*crop.height/crop.width)),Image.Resampling.LANCZOS),xy)
    panel((105,291,510,620),(503,23),507)
    panel((618,282,1079,476),(1028,23),859)
    panel((20,749,1080,972),(32,458),1855)
    frames.append((canvas,point(*target)))
fps=24
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(fps),'-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','Pebble-Trouble-pilot.mp4'],stdin=subprocess.PIPE)
def ease(t):
    u=max(0,min(1,t))
    return u*u*(3-2*u)
for i in range(39*fps):
    t=i/fps
    j=sum(t>=v for v in clicks)
    im=frames[j][0].copy()
    d=ImageDraw.Draw(im)
    x,y=460,781
    for k,start in enumerate([2.4,4.05,12.85,23.55]):
        a,b=frames[k][1]
        u=ease((t-start)/(1.25 if k==2 else .8))
        x,y=x+(a-x)*u,y+(b-y)*u
    if 14.25<t<19.15:
        d.rounded_rectangle((1598,32,1879,200),radius=18,outline='#e79914',width=7)
    if t>28:
        d.rounded_rectangle((1042,318,1520,378),radius=12,outline='#b23f2f',width=5)
    for v in clicks:
        if 0<=t-v<.42:
            r=14+90*(t-v)
            d.ellipse((x-r,y-r,x+r,y+r),outline='#ef9914',width=5)
    if t<28.6:
        pts=[(x+a,y+b) for a,b in [(0,0),(4,49),(16,38),(28,59),(38,53),(26,33),(43,31),(0,0)]]
        d.polygon(pts,fill='#ffcb50')
        d.line(pts,fill='#142336',width=4,joint='curve')
    for start,end,key in cues:
        if start<=t<end:
            who,line=lines[key]
            d.text((55,955),who,font=font(36,True),fill='#ffcf6a' if who=='ADAM' else '#75ded3',anchor='lm')
            d.multiline_text((267,956),textwrap.fill(line,43) if len(line)>58 else line,font=font(44),fill='white',anchor='lm',spacing=12)
    if i in (240,390,720): im.resize((960,540)).save(f'{i}.png')
    p.stdin.write(im.tobytes())
p.stdin.close()
assert p.wait()==0

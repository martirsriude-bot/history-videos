"""python3 engine/make.py episodes/X.json tts|sheet|video   (see engine/GUIDE.md)"""
import json,math,os,subprocess,sys,skia,numpy as np
EP=sys.argv[1];MODE=sys.argv[2];E=json.load(open(EP));SC=E["scenes"];slug=E["slug"]
OUT=f"work/{slug}";os.makedirs(OUT,exist_ok=True);DATA="work/data"
W,H,FPS,CY=1080,1920,30,800
def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k=Kokoro(f"{DATA}/kokoro-v1.0.onnx",f"{DATA}/voices-v1.0.bin");sr=24000;v=E.get("voice","am_michael")
    out=[np.zeros(int(.2*sr),np.float32)];t=.2;T=[]
    for s in SC:
        a,sr=k.create(s.get("say",s["text"]),voice=v,speed=E.get("speed",1.2),lang="en-gb" if v[0]=="b" else "en-us")
        T.append(dict(text=s["text"],start=t,end=t+len(a)/sr));g=np.zeros(int(.22*sr),np.float32);out+=[a.astype(np.float32),g];t+=(len(a)+len(g))/sr
    out.append(np.zeros(sr,np.float32));a=np.concatenate(out);n=len(a);x=np.arange(n)/sr;pad=np.zeros(n)
    tr=2**(E.get("music",0)/12)
    for i in range(int(n/sr/6)+2):
        c=[(110,164.8,220,261.6),(87.3,130.8,174.6,220),(98,146.8,196,246.9),(82.4,123.5,164.8,196)][i%4]
        env=np.clip(1-abs(x-(i*6+3))/4.5,0,1)
        for f in c: pad+=env*(np.sin(2*np.pi*f*tr*x)+.4*np.sin(2*np.pi*f*tr*1.004*x))
    pad*=.056/abs(pad).max()
    sf.write(f"{OUT}/audio.wav",np.clip(a/abs(a).max()*.85+pad,-1,1),sr)
    json.dump(dict(lines=T,dur=n/sr),open(f"{OUT}/t.json","w"));print("duration %.1fs"%(n/sr))
if MODE=="tts": tts();sys.exit()
J=json.load(open(f"{OUT}/t.json"));L=J["lines"];D=J["dur"]
assert [l["text"] for l in L]==[s["text"] for s in SC],"text changed: run tts again"
PAL={"navy":dict(sea="#12283a",glow="#2b4a60",land="#e6d9bd",line="#6d5f49",tag="#f4b73b"),
"slate":dict(sea="#1d2030",glow="#3a3f5c",land="#cfd3df",line="#62687e",tag="#ff8a5c"),
"forest":dict(sea="#10302f",glow="#29524f",land="#e4dfc8",line="#6b6a50",tag="#e9c46a"),
"parchment":dict(sea="#8fb0b5",glow="#a9c5c8",land="#f3e6c8",line="#86714c",tag="#a63d2f"),
"plum":dict(sea="#291b38",glow="#4b3563",land="#e9dcd6",line="#75606a",tag="#f2a65a")}[E.get("palette","navy")]
COL=dict(red="#d1452f",blue="#4f8fc0",gold="#eda92b",green="#5a9a5f",purple="#8a5fae",teal="#2f9c95",grey="#a7a59c",land=PAL["land"])
INK="#0c1a26"
def hx(c,a=1): return skia.Color(int(c[1:3],16),int(c[3:5],16),int(c[5:7],16),int(255*max(0,min(1,a))))
def mix(a,b,t): return "#"+"".join("%02x"%round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in(1,3,5))
def sm(x): x=max(0,min(1,x));return x*x*(3-2*x)
c0=E.get("center") or [np.mean([s["cam"][0] for s in SC]),np.mean([s["cam"][1] for s in SC])]
lo0,la0=map(math.radians,c0)
def P(lo,la):
    lo,la=math.radians(lo)-lo0,math.radians(la)
    c=math.sin(la0)*math.sin(la)+math.cos(la0)*math.cos(la)*math.cos(lo);k=math.sqrt(2/max(1+c,.02))
    return 1000*k*math.cos(la)*math.sin(lo),-1000*k*(math.cos(la0)*math.sin(la)-math.sin(la0)*math.cos(la)*math.cos(lo)),c
# pieces split off (or reassigned) by polygon bounding box: country,(lon0,lon1,lat0,lat1),new name
SPLIT=[("Russia",(19,23.5,54,56),"Kaliningrad"),("Russia",(32,37,44,46.6),"Ukraine"),("United States of America",(-180,-129.9,51,72),"Alaska"),
("United States of America",(172,180,51,54),"Alaska"),("United States of America",(-161,-154,18,23),"Hawaii"),("France",(-55,-51,2,6),"French Guiana"),
("Denmark",(-75,-10,59,84),"Greenland"),("Spain",(-19,-13,27,30),"Canary Islands"),("Portugal",(-32,-24,36,40),"Azores"),("Norway",(10,34,74,81),"Svalbard")]
def load(fn):
    A=json.load(open(f"{DATA}/package/{fn}"));sx,sy=A["transform"]["scale"];tx,ty=A["transform"]["translate"];arcs=[]
    for a in A["arcs"]:
        x=y=0;o=[]
        for p in a: x+=p[0];y+=p[1];o.append((x*sx+tx,y*sy+ty))
        arcs.append(o)
    C={}
    for g in A["objects"]["countries"]["geometries"]:
        n=g["properties"]["name"];ps=g.get("arcs",[]);ps=[ps] if g["type"]=="Polygon" else ps
        for p in ps:
            rs=[]
            for r in p:
                o=[]
                for i in r: a=arcs[i] if i>=0 else arcs[~i][::-1];o+=a[1:] if o else a
                rs.append(o)
            xs=[q[0] for q in rs[0]];ys=[q[1] for q in rs[0]];m=n
            for a,b,nn in SPLIT:
                if a==n and b[0]<=min(xs) and max(xs)<=b[1] and b[2]<=min(ys) and max(ys)<=b[3]: m=nn
            pr=[[P(*q) for q in r] for r in rs]
            if min(q[2] for q in pr[0])<-.85: continue
            path=skia.Path()
            for r in pr: path.addPoly([skia.Point(q[0],q[1]) for q in r],True)
            path.setFillType(skia.PathFillType.kEvenOdd)
            C.setdefault(m,skia.Path()).addPath(path);C[m].setFillType(skia.PathFillType.kEvenOdd)
    return C
FINE,COARSE=load("countries-10m.json"),load("countries-50m.json")
for s in SC:
    for n in list(s.get("colors",{}))+s.get("outline",[]):
        if n not in FINE: sys.exit(f"unknown country '{n}'. Close: {[k for k in FINE if n[:4].lower() in k.lower()]}")
def area(a):
    p=skia.Path();p.addPoly([skia.Point(*P(*q)[:2]) for q in a["points"]],True);return p
fb=skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf") or skia.Typeface("DejaVu Sans",skia.FontStyle.Bold())
def tw(s,z): return skia.Font(fb,z).measureText(s)
def text(c,s,x,y,z,col,a=1,hw=.18,al=.5):
    f=skia.Font(fb,z);x-=f.measureText(s)*al
    if hw: c.drawString(s,x,y,f,skia.Paint(AntiAlias=True,Color=hx(INK,a),Style=skia.Paint.kStroke_Style,StrokeWidth=z*hw,StrokeJoin=skia.Paint.kRound_Join))
    c.drawString(s,x,y,f,skia.Paint(AntiAlias=True,Color=hx(col,a)))
chunks=[]
for l in L:
    ws=l["text"].split();cur=[];cs=[]
    for w in ws:
        cur.append(w)
        if len(" ".join(cur))>=20 or w[-1] in ",.?!:;": cs.append(" ".join(cur));cur=[]
    if cur: cs.append(" ".join(cur))
    m=[]
    for c in cs:
        if m and (len(c)<9 or len(m[-1])<9) and len(m[-1]+c)<34: m[-1]+=" "+c
        else: m.append(c)
    tot=sum(len(c)+3 for c in m);t=l["start"]
    for c in m: d=(l["end"]-l["start"])*(len(c)+3)/tot;chunks.append((t,t+d,c));t+=d
ST=[-1]+[l["start"]-.15 for l in L[1:]]
def cam(i,t):
    s=SC[i];en=ST[i+1] if i+1<len(SC) else D;st=max(ST[i],0);d=(t-st)/max(en-st,.1)
    x,y,_=P(*s["cam"][:2]);return x,y,math.log(1080*6.371/s["cam"][2])+.05*d
def frame(c,t):
    i=max(j for j,q in enumerate(ST) if t>=q);s=SC[i];p=SC[i-1] if i else s
    u=sm((t-ST[i])/.8) if i else 1;en=ST[i+1] if i+1<len(SC) else D
    X,Y,lz=cam(i,t)
    if i:
        X0,Y0,l0=cam(i-1,ST[i]);v=sm((t-ST[i])/min(1.9,(en-ST[i])*.6));X=X0+(X-X0)*v;Y=Y0+(Y-Y0)*v;lz=l0+(lz-l0)*v
    z=math.exp(lz);km=1080*6.371/z;C=COARSE if km>4500 else FINE
    scr=lambda lo,la:((P(lo,la)[0]-X)*z+W/2,(P(lo,la)[1]-Y)*z+CY)
    c.clear(hx(PAL["sea"]));view=skia.Rect.MakeLTRB(X-W/2/z-20/z,Y-CY/z-20/z,X+W/2/z+20/z,Y+(H-CY)/z+20/z)
    V=[(n,q) for n,q in C.items() if skia.Rect.Intersects(q.getBounds(),view)]
    c.save();c.translate(W/2-X*z,CY-Y*z);c.scale(z,z)
    fill=lambda q,col,a=1:c.drawPath(q,skia.Paint(AntiAlias=True,Color=hx(col,a)))
    line=lambda q,col,w,a=1:a>.01 and c.drawPath(q,skia.Paint(AntiAlias=True,Color=hx(col,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w/z,StrokeJoin=skia.Paint.kRound_Join))
    for n,q in V: line(q,PAL["glow"],14)
    cc=lambda sc,n:COL[sc.get("colors",{}).get(n,"land")]
    for n,q in V: col=mix(cc(p,n),cc(s,n),u);fill(q,col);line(q,col,1.5)
    for sc,a in ((p,1-u),(s,u)):
        for ar in (sc.get("areas",[]) if i or a>.5 else []):
            if a<.01: continue
            if i and sc is p and ar in s.get("areas",[]): continue
            if sc is s and i and ar in p.get("areas",[]): a=1
            pa=area(ar)
            c.save()
            if ar.get("clip",True):
                lp=skia.Path()
                for n,q in V: lp.addPath(q)
                c.clipPath(lp,True)
            c.drawPath(pa,skia.Paint(AntiAlias=True,Color=hx(COL[ar["color"]],a*.8),PathEffect=skia.CornerPathEffect.Make(30/z)));c.restore()
    b=lambda sc:1. if sc.get("borders",True) else 0.
    ba=b(p)*(1-u)+b(s)*u
    for n,q in V: line(q,PAL["line"],2.2,ba)
    for n,q in V:
        o=(n in p.get("outline",[]))*(1-u)+(n in s.get("outline",[]))*u;line(q,"#ffffff",5+4*(.5+.5*math.sin(t*4)),o)
    c.restore()
    for ar in s.get("arrows",[]):
        g=sm((t-max(ST[i],0)-ar.get("delay",1))/1.5);a=min(1,g*8)*(1-sm((t-en+.35)/.3))
        if g<=0 or a<.01: continue
        p0,p2=scr(*ar["from"]),scr(*ar["to"]);bd=ar.get("bend",.2);p1=((p0[0]+p2[0])/2+(p2[1]-p0[1])*bd,(p0[1]+p2[1])/2-(p2[0]-p0[0])*bd)
        pt=lambda v:tuple((1-v)**2*p0[k]+2*v*(1-v)*p1[k]+v*v*p2[k] for k in(0,1))
        q=skia.Path();q.moveTo(*p0)
        for k in range(1,41): q.lineTo(*pt(g*k/40))
        e,f=pt(g),pt(max(0,g-.03));an=math.atan2(e[1]-f[1],e[0]-f[0]);col=COL[ar.get("color","red")]
        h=skia.Path();h.addPoly([skia.Point(e[0]+math.cos(an+d)*r,e[1]+math.sin(an+d)*r) for d,r in((0,44),(2.3,42),(-2.3,42))],True)
        for w,cl in((26,INK),(16,col)): 
            c.drawPath(q,skia.Paint(AntiAlias=True,Color=hx(cl,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w))
            c.drawPath(h,skia.Paint(AntiAlias=True,Color=hx(cl,a),Style=skia.Paint.kStrokeAndFill_Style,StrokeWidth=max(1,w-16)))
    boxes=[]
    def items(key):
        A,B=p.get(key,[]),s.get(key,[])
        for it in B: yield it,(1 if (i==0 or it in A) else sm((t-ST[i]-.6)/.5))
        if i:
            for it in A:
                if it not in B: yield it,1-sm((t-ST[i])/.35)
    def put(name,x,y,size,col,a,al):
        w=tw(name,size);l=min(max(x-w*al,28),W-28-w);y=max(y,440)
        text(c,name,l,y,size,col,a,al=0)
        if a>.9: boxes.append((name,l,y-size*.8,l+w,y+size*.15))
    for it,a in items("cities"):
        x,y=scr(it["lon"],it["lat"])
        if a>.01 and -50<x<W+50 and -50<y<H:
            for r,cl in((13,INK),(8,"#ffffff")): c.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Color=hx(cl,a)))
            sd=it.get("side","top");dx,dy,al=dict(top=(0,-28,.5),bottom=(0,60,.5),left=(-28,15,1),right=(28,15,0))[sd]
            put(it["name"],x+dx,y+dy,it.get("size",42),"#ffffff",a,al)
    for it,a in items("labels"):
        x,y=scr(it["lon"],it["lat"])
        if a>.01 and -150<x<W+150 and 0<y<H: put(it["name"],x,y,it.get("size",46),"#a9d3f0" if it.get("water") else "#ffffff",a,.5)
    tag=s["tag"];pop=1+.2*(1-sm((t-ST[i])/.3)) if i and p["tag"]!=tag else 1
    z0=min(92,92*860/max(tw(tag,92),1))*pop;w=tw(tag,z0)
    c.drawRoundRect(skia.Rect.MakeXYWH(W/2-w/2-44,300-z0,w+88,z0*1.42),18,18,skia.Paint(AntiAlias=True,Color=hx(PAL["tag"])))
    text(c,tag,W/2,300,z0,"#ffffff" if E.get("palette")=="parchment" else "#14212c",hw=0)
    if s.get("sub"): text(c,s["sub"],W/2,414,min(56,56*960/tw(s["sub"],56)),"#ffffff",sm((t-ST[i]-.5)/.4) if i else 1)
    act=[q for q in chunks if q[0]<=t<q[1]+.12]
    if act:
        r=[""];tx=act[-1][2];lim=680 if tw(tx,66)>980 else 980
        for wd in tx.split():
            if tw((r[-1]+" "+wd).strip(),66)>lim: r.append(wd)
            else: r[-1]=(r[-1]+" "+wd).strip()
        for j,q in enumerate(r): text(c,q,W/2,1330+j*84,66,"#ffffff",hw=.24)
        boxes.append(("CAPTION",60,1270,1020,1330+(len(r)-1)*84+10))
    return boxes
if MODE=="sheet":
    n=len(SC);cols=5;rows=-(-n//cols);sh=skia.Surface(cols*432,rows*768);k=sh.getCanvas();s=skia.Surface(W,H)
    for i,l in enumerate(L):
        bx=frame(s.getCanvas(),l["start"]+(l["end"]-l["start"])*.8)
        k.drawImageRect(s.makeImageSnapshot(),skia.Rect.MakeXYWH(i%cols*432,i//cols*768,432,768),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
        for a in range(len(bx)):
            for b in range(a):
                A,B=bx[a],bx[b]
                if A[1]<B[3] and B[1]<A[3] and A[2]<B[4] and B[2]<A[4]: print(f"scene {i}: overlap {B[0]} / {A[0]}")
    sh.makeImageSnapshot().save(f"{OUT}/sheet.png");print(f"{OUT}/sheet.png")
elif MODE.startswith("part"):
    k=int(MODE[4:]);N=int(D*FPS);h=N//2;R=range(0,h) if k==0 else range(h,N)
    p=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",f"{OUT}/s{k}.mp4"],stdin=subprocess.PIPE)
    s=skia.Surface(W,H)
    for i in R: frame(s.getCanvas(),i/FPS);p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close();sys.exit(p.wait())
elif MODE=="video":
    ps=[subprocess.Popen([sys.executable,__file__,EP,f"part{k}"]) for k in(0,1)]
    if any([p.wait() for p in ps]): sys.exit("render failed")
    open(f"{OUT}/l.txt","w").write("file s0.mp4\nfile s1.mp4\n")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-i",f"{OUT}/l.txt","-i",f"{OUT}/audio.wav","-map","0:v","-map","1:a","-c:v","copy","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:a","aac","-b:a","160k","-movflags","+faststart",f"{OUT}/{slug}.mp4"],check=True)
    print(f"{OUT}/{slug}.mp4 %.1f MB %.1fs"%(os.path.getsize(f"{OUT}/{slug}.mp4")/1e6,D))

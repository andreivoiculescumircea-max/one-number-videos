import numpy as np, json, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS=1080,1920,30;DY=70
M=json.load(open('meta.json'));TOT=M['total'];LN=M['meta']
GF='/usr/share/fonts/truetype/google-fonts/';OF=GF+'ofl/';DJ='/usr/share/fonts/truetype/dejavu/'
FONTS={'neon':{'hero':OF+'anton/Anton-Regular.ttf','body':GF+'Poppins-Bold.ttf'},'paper':{'hero':OF+'archivoblack/ArchivoBlack-Regular.ttf','body':OF+'archivoblack/ArchivoBlack-Regular.ttf'},'term':{'hero':DJ+'DejaVuSansMono-Bold.ttf','body':DJ+'DejaVuSansMono-Bold.ttf'}}
HS={'neon':1.25,'paper':.9,'term':.85}
# ---- brand/spec: swap this for the next video ----
SPEC=dict(brand='ONE NUMBER',ves_now=938,ves_pts=[(0,262),(23,301),(170,549),(250,773),(294,859),(365,938)],ves_flag=[(255,205,0),(0,36,125),(207,20,43)],
 ir_now=3000000,ir_flag=[(35,159,64),(255,255,255),(218,0,0)],
 ticker=[('USD/VES','938.40'),('USD/IRR','3,024,000'),('EUR/VES','1,021.45'),('VES 1Y','x3.6'),('IRR 1Y','x2.4'),('IRR OFFICIAL','1,983,316')],
 src='Dec 2026 · VES: BCV official · IRR: Tehran open market')
THEMES={
'neon':dict(bg1=(16,30,72),bg2=(4,7,18),INK=(255,255,255),MUT=(140,150,190),HI=(255,200,60),UP=(46,229,157),DN=(255,77,109),DN2=(255,100,70),PAN=(24,36,82),LINE=(40,55,100),ONHI=(40,25,0),DOT=(255,200,60),NUMC=(255,200,60),NUM2=(255,100,70),STW=7,CARD='glow',CAP='outline',GL=1.),
'paper':dict(bg1=(244,238,220),bg2=(244,238,220),INK=(17,17,17),MUT=(105,98,82),HI=(255,208,0),UP=(18,150,84),DN=(226,52,66),DN2=(226,52,66),PAN=(255,255,255),LINE=(205,196,172),ONHI=(17,17,17),DOT=(17,17,17),NUMC=(17,17,17),NUM2=(226,52,66),STW=0,CARD='brutal',CAP='label',GL=0.),
'term':dict(bg1=(8,16,13),bg2=(3,5,4),INK=(225,250,230),MUT=(100,140,115),HI=(255,176,0),UP=(60,255,120),DN=(255,70,70),DN2=(255,130,40),PAN=(12,26,20),LINE=(30,64,48),ONHI=(0,0,0),DOT=(255,176,0),NUMC=(255,176,0),NUM2=(255,130,40),STW=0,CARD='sharp',CAP='term',GL=.7)}
TN='neon';WHT=(255,255,255);_f={};_g={}
def set_theme(n):
    global TN,BG,PT;TN=n;globals().update(THEMES[n]);_f.clear()
    yy=np.linspace(0,1,H)[:,None,None];xx=np.linspace(-1,1,W)[None,:,None]
    a=np.array(THEMES[n]['bg1']);b=np.array(THEMES[n]['bg2']);arr=(a*(1-yy)+b*yy)*(1-.35*xx**2 if n!='paper' else 1)
    if n=='paper':arr=arr+np.random.RandomState(7).randn(H,W,1)*3.5
    BG=Image.fromarray(arr.clip(0,255).astype(np.uint8))
    random.seed(4);PT=[(random.random()*W,random.random()*H,random.uniform(15,60),random.uniform(2,7)) for _ in range(46)]
def F(sz,k='body'):
    sz=max(8,int(sz*(HS[TN] if k=='hero' else 1)))
    if (sz,k) not in _f:_f[(sz,k)]=ImageFont.truetype(FONTS[TN][k],sz)
    return _f[(sz,k)]
cl=lambda x,a=0,b=1:max(a,min(b,x))
def eo(x):x=cl(x);return 1-(1-x)**3
def eio(x):x=cl(x);return 3*x*x-2*x**3
def eb(x,s=1.7):x=cl(x);return 1+(s+1)*(x-1)**3+s*(x-1)**2
lerp=lambda a,b,t:a+(b-a)*t
mix=lambda c1,c2,t:tuple(int(lerp(a,b,cl(t))) for a,b in zip(c1,c2))
def T(d,xy,s,sz,fill=None,k='body',anc='mm',stw=None):
    w=STW*(sz/100) if stw is None else stw
    d.text(xy,s,font=F(sz,k),fill=fill or INK,anchor=anc,stroke_width=int(w) if TN=='neon' else 0,stroke_fill=(0,0,0))
def hero(d,xy,s,sz,fill,hl=False):
    T(d,xy,s,sz,fill,'hero')
    if hl and TN=='paper':
        w=d.textlength(s,font=F(sz,'hero'));d.rectangle([xy[0]-w/2-14,xy[1]+sz*.18,xy[0]+w/2+14,xy[1]+sz*.5],fill=HI);T(d,xy,s,sz,fill,'hero')
def card(d,box,fill=None,outline=None,r=40,w=8):
    x0,y0,x1,y1=box
    if CARD=='brutal':d.rounded_rectangle([x0+12,y0+12,x1+12,y1+12],r,fill=(17,17,17));d.rounded_rectangle(box,r,fill=fill or PAN,outline=(17,17,17),width=7)
    elif CARD=='sharp':d.rectangle(box,fill=fill or PAN,outline=outline or HI,width=4)
    else:d.rounded_rectangle(box,r,fill=fill or PAN,outline=outline or LINE,width=w)
def glow(col,r):
    if (col,r) not in _g:
        s=r*3;im=Image.new('RGBA',(s*2,s*2),col+(0,));ImageDraw.Draw(im).ellipse([s-r,s-r,s+r,s+r],fill=col+(255,));_g[(col,r)]=im.filter(ImageFilter.GaussianBlur(r*.7))
    return _g[(col,r)]
def putglow(L,cx,cy,col,r,a=1.):
    a*=GL
    if a<=.02:return
    sp=glow(col,r);s=r*3
    if a<1:sp=sp.copy();sp.putalpha(sp.getchannel('A').point(lambda v:int(v*a)))
    L.paste(sp,(int(cx-s),int(cy-s)),sp)
def bgframe(t):
    im=BG.copy();d=ImageDraw.Draw(im)
    if TN=='neon':
        for x,y0,sp,r in PT:
            y=(y0-sp*t)%H;x=x+math.sin(t*.6+y0)*20;d.ellipse([x-r,y-r,x+r,y+r],fill=(25+int(r*4),45+int(r*6),100+int(r*9)))
    elif TN=='paper':
        for x,y0,sp,r in PT[:30]:
            y=(y0-sp*.6*t)%H;c=(206,196,170);d.line([x-r*2,y,x+r*2,y],fill=c,width=4);d.line([x,y-r*2,x,y+r*2],fill=c,width=4)
    else:
        for i in range(0,W,90):d.line([i,0,i,H],fill=(14,32,24),width=2)
        for k in range(24):y=(k*90-t*35)%H;d.line([0,y,W,y],fill=(14,32,24),width=2)
    return im
# ---- shared objects ----
def mknote(w,h,c1,c2,dark,big,bs,top,bot,corner=None):
    yy=np.linspace(0,1,h)[:,None,None];xx=np.linspace(0,1,w)[None,:,None];k=xx*.6+yy*.4
    im=Image.fromarray((np.array(c1)*(1-k)+np.array(c2)*k).clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im)
    for r in range(40,w//2,16):d.ellipse([w/2-r*1.5,h/2-r*.8,w/2+r*1.5,h/2+r*.8],outline=mix(c1,(255,255,255),.12),width=2)
    d.rounded_rectangle([14,14,w-14,h-14],26,outline=dark,width=6)
    if corner:d.ellipse([w/2-110,h/2-110,w/2+110,h/2+110],fill=mix(c1,(0,0,0),.25),outline=dark,width=6)
    f=lambda s,z:ImageFont.truetype(GF+'Poppins-Bold.ttf',z)
    d.text((w/2,h/2+5),big,font=f(0,bs),fill=dark,anchor='mm');d.text((w/2,48),top,font=f(0,26),fill=dark,anchor='mm');d.text((w/2,h-48),bot,font=f(0,40),fill=dark,anchor='mm')
    if corner:
        for x,y in((70,70),(w-70,70),(70,h-70),(w-70,h-70)):d.text((x,y),corner,font=f(0,64),fill=dark,anchor='mm')
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],34,fill=255);im=im.convert('RGBA');im.putalpha(m);return im
BILL=mknote(820,400,(28,140,92),(60,210,150),(4,58,36),'1',190,'THE UNITED STATES OF AMERICA','ONE DOLLAR','1')
NOTE=mknote(860,380,(150,20,50),(255,90,105),(255,235,235),'1,000,000',120,'',' RIAL')
BA=np.array(BILL);xs=np.arange(820);rg=np.random.RandomState(3)
nz=sum(np.sin(xs*f+rg.rand()*6.28)*a for f,a in[(.021,1),(.057,.7),(.13,.5),(.31,.3)]);nz=((nz-nz.min())/(nz.max()-nz.min()))**2.2
DR=[(rg.randint(30,790),3.4+rg.rand()*2.6,rg.randint(7,13)) for _ in range(36)]
def meltimg(m,t):
    if m<=0:return BILL
    yo=np.arange(920)[:,None].astype(np.float32);dd=(m*(40+520*nz))[None,:].astype(np.float32)
    ys=yo*400/(400+dd);xi=(xs[None,:]+np.sin(yo*.025+t*5)*m*16).astype(int).clip(0,819)
    out=BA[np.clip(ys.astype(int),0,399),xi].copy();out[...,3]=(out[...,3]*(yo<400+dd)*np.clip(1-m*.9*(ys/400)**1.6,0,1)).astype(np.uint8);return Image.fromarray(out)
def flag(d,x,y,cols,w=130,h=87):
    for i,c in enumerate(cols):d.rectangle([x,y+i*h/3,x+w,y+(i+1)*h/3],fill=c)
    d.rectangle([x,y,x+w,y+h],outline=INK if TN=='paper' else (0,0,0),width=3)
# ---- scenes ----
def stick(L,b,x,y,off=14):
    if TN=='paper':
        sh=Image.new('RGBA',b.size,(17,17,17,0));sh.putalpha(b.getchannel('A').point(lambda v:v));L.paste(sh,(x+off,y+off),sh)
    L.paste(b,(x,y),b)
def sc0(L,t):
    d=ImageDraw.Draw(L);m=eio((t-3.3)/3.2);cx,cy=540,730+math.sin(t*2.2)*10*(1-m)
    putglow(L,cx,cy+60,UP,250,.55*(1-.8*m))
    s=lerp(1.15,1,eo(t/.45))
    if t<.45:b=BILL.resize((int(820*s),int(400*s)));stick(L,b,int(cx-b.width/2),int(cy-b.height/2))
    else:b=meltimg(m,t);stick(L,b,int(cx-410),int(cy-200),int(14*(1-m)))
    for col,ts,r in DR:
        if t>ts:
            y=cy+200+eio((ts-3.3)/3.2)*(40+520*nz[col])+550*(t-ts)**2
            if y<1500:d.ellipse([cx-410+col-r,y-r*1.5,cx-410+col+r,y+r*1.5],fill=(46,210,150,255))
    if t<3.3:hero(d,(540,300),'$1 = $1 ?',130*eb(t/.35),INK)
    else:hero(d,(540,300),'MELTING',140,DN if int(t*8)%2 else mix(DN,INK,.4))
def sc1(L,t):
    d=ImageDraw.Draw(L);flag(d,300,170,SPEC['ves_flag'],120,80);T(d,(480,212),'VENEZUELA',70,INK,anc='lm')
    n=SPEC['ves_now']
    if t<.5:hero(d,(540,410),'$1',270*eb(t/.4),UP)
    else:hero(d,(540,410),str(int(n*eo((t-.5)/2.))),270,NUMC,True)
    T(d,(540,590),'bolívars per $1',58,MUT)
    for i in range(n):
        p=eo((t-.4-i*.0016)/.9)
        if p<=0:continue
        tx,ty=137+(i%36)*23,665+(i//36)*23;x,y=lerp(540,tx,p),lerp(410,ty,p);r=lerp(3,9,p)+.7*math.sin(t*4-i*.05)
        b=.78+.22*math.sin(t*5-i*.04);d.ellipse([x-r,y-r,x+r,y+r],fill=HI if TN=='paper' else tuple(int(c*b) for c in DOT),outline=INK if TN=='paper' else None,width=2)
def chartdata():
    P=SPEC['ves_pts'];DD=np.linspace(0,365,240);VR=np.interp(DD,[p[0] for p in P],[p[1] for p in P]);return DD,VR,np.convolve(np.pad(VR,10,mode='edge'),np.ones(21)/21,'valid')
DD,VR,VS=chartdata();CX=lambda dy:110+dy/365*870;CY=lambda v:1150-v/1000*760
def sc2(L,t):
    d=ImageDraw.Draw(L);card(d,[60,310,1020,1260],r=40);T(d,(540,215),'BOLÍVARS PER $1',64,INK);T(d,(540,285),'official Central Bank rate',36,MUT)
    for v in(250,500,750,1000):d.line([110,CY(v),980,CY(v)],fill=LINE,width=3);T(d,(95,CY(v)),str(v),30,MUT,anc='rm')
    p=eio((t-.5)/2.6);n=max(2,int(p*240));pts=[(CX(DD[i]),CY(VS[i])) for i in range(n)]
    if n>2:
        A=Image.new('RGBA',(900,800),(0,0,0,0));ImageDraw.Draw(A).polygon([(x-100,y-380) for x,y in pts]+[(pts[-1][0]-100,770),(10,770)],fill=DN+(70,));L.paste(A,(100,380),A)
        d.line(pts,fill=INK if TN=='paper' else mix(DN,BG.getpixel((5,5)),.7),width=24 if TN=='paper' else 26,joint='curve');d.line(pts,fill=DN,width=12,joint='curve')
        if TN!='paper':d.line(pts,fill=mix(DN,WHT,.6),width=5,joint='curve')
    hx,hy=pts[-1];putglow(L,hx,hy,DN,34,.9);d.ellipse([hx-20,hy-20,hx+20,hy+20],fill=HI if TN=='paper' else WHT,outline=INK if TN=='paper' else None,width=6)
    T(d,(min(max(hx,200),880),max(hy-75,385)),str(int(VR[n-1])),88,INK,'hero')
    T(d,(CX(0),1205),'Dec 2025',34,MUT);T(d,(CX(365),1205),'Dec 2026',34,MUT)
    if t>3.2:
        s=eb((t-3.2)/.45);card(d,[420-290*s,520-90*s,420+290*s,520+90*s],fill=DN,r=int(60*s));T(d,(420,520),'–72%',int(130*s)+8,WHT,'hero',stw=0)
def sc3(L,t):
    d=ImageDraw.Draw(L);flag(d,390,170,SPEC['ir_flag'],120,80);T(d,(625,212),'IRAN',70,INK,anc='lm')
    x=cl((t-.4)/1.6);n=int(SPEC['ir_now']*(1-(1-x)**5));s=f'{n:,}'+('+' if x>=1 else '')
    hero(d,(540,430),s,160,NUM2);T(d,(540,560),'rial per $1  (open market)',52,MUT)
    if t>2.0:
        for k in range(3):
            r=(t-2.0-k*.18)*1000
            if r>0:d.ellipse([540-r,430-r*.6,540+r,430+r*.6],outline=mix(NUM2,BG.getpixel((5,5)),r/1100),width=10)
    for i,ch in enumerate('3000000'):
        p=eb((t-.3-i*.12)/.45)
        if p<=0:continue
        x_=540-3*135+i*135;y_=900-(1-p)*140
        card(d,[x_-58,y_-72,x_+58,y_+72],fill=(17,17,17) if TN=='paper' else PAN,r=22,outline=HI if i else NUM2);T(d,(x_,y_+6),ch,110,WHT if i==0 else HI,'hero',stw=0)
    if t>1.4:T(d,(540,1110),'A year ago: about 1.2 million',46,MUT)
def sc4(L,t):
    d=ImageDraw.Draw(L)
    if t<1.3:
        s=eb(t/.4)*(1-.85*eio((t-.7)/.6));y=lerp(560,900,eio((t-.7)/.6));b=NOTE.resize((max(2,int(860*s)),max(2,int(380*s))));stick(L,b,int(540-b.width/2),int(y-b.height/2))
    else:
        u=t-1.3;s=eb(u/.4);r=int(190*s);putglow(L,540,900,(255,200,60),200,.7)
        if r>2:
            d.ellipse([540-r+10,900-r+10,540+r+10,900+r+10],fill=(17,17,17)) if TN=='paper' else None
            d.ellipse([540-r,900-r,540+r,900+r],fill=(255,200,60),outline=(255,230,140) if TN!='paper' else (17,17,17),width=10);d.ellipse([540-r*.82,900-r*.82,540+r*.82,900+r*.82],outline=(200,140,20),width=6);T(d,(540,905),'33¢',150*s+2,(90,55,0),'hero',stw=0)
        for k in range(28):
            a=k*math.pi*2/28;r0=230+eo(u/.7)*160;e=60*(1-cl(u/.9));d.line([540+math.cos(a)*r0,900+math.sin(a)*r0,540+math.cos(a)*(r0+e),900+math.sin(a)*(r0+e)],fill=HI if TN!='paper' else INK,width=8)
        T(d,(540,1180),'US dollars',48,MUT)
def sc5(L,t):
    d=ImageDraw.Draw(L);C=[('INFLATION',DN,.3),('SANCTIONS',DN2 if TN!='paper' else (240,120,40),1.2),('LOST TRUST',HI,2.1)]
    for i,(s,c,t0) in enumerate(C):
        p=eb((t-t0)/.5);x=540+(1-p)*900;y=370+i*260
        card(d,[x-440,y-100,x+440,y+100],outline=c);ix=x-340;d.ellipse([ix-60,y-60,ix+60,y+60],fill=c,outline=INK if TN=='paper' else None,width=5)
        ic=INK if (TN=='paper' and i==2) or i==2 and TN!='neon' else WHT
        if i==0:d.polygon([(ix-35,y+28),(ix,y-34),(ix+35,y+28),(ix+14,y+28),(ix,y-2),(ix-14,y+28)],fill=WHT)
        if i==1:d.ellipse([ix-34,y-34,ix+34,y+34],outline=WHT,width=9);d.line([ix-24,y+24,ix+24,y-24],fill=WHT,width=9)
        if i==2:d.ellipse([ix-34,y-30,ix,y+4],fill=ic);d.ellipse([ix,y-30,ix+34,y+4],fill=ic);d.polygon([(ix-33,y-5),(ix+33,y-5),(ix,y+36)],fill=ic);d.line([ix,y-26,ix-8,y,ix+6,y+16],fill=c,width=6)
        T(d,(x+30,y+4),s,72,INK,'hero')
    q=cl((t-.3)/2.5);pts=[]
    for i in range(int(q*90)+1):
        a=i*10;y=1180
        if a<430:y+=[0,-60,70,-120,0,40,0,0][(a//18)%8]*(1 if a>60 else 0)
        pts.append((90+i*10,y))
    if len(pts)>1:d.line(pts,fill=DN if q<1 else MUT,width=8)
def sc6(L,t):
    d=ImageDraw.Draw(L);pu=1+.05*math.sin(t*4);putglow(L,540,520,UP,int(300*pu),.5*cl(t/.6))
    for k in range(3):
        r=((t*.5+k/3)%1)*700;d.ellipse([540-r,520-r*.5,540+r,520+r*.5],outline=mix(UP,BG.getpixel((5,5)),r/700),width=6)
    for k in range(8):
        a=t*1.2+k*math.pi/4;x,y=540+math.cos(a)*400,520+math.sin(a)*130;d.ellipse([x-22,y-22,x+22,y+22],fill=(255,200,60),outline=INK if TN=='paper' else None,width=4)
    hero(d,(540,520),'TRUST',270*eb(t/.7),UP,True)
    if t>.6:T(d,(540,740),'= the real value of money',58,INK)
    if t>2.4:
        s=eb((t-2.4)/.5);card(d,[540-330*s,1010-75*s,540+330*s,1010+75*s],fill=HI,r=int(75*s));T(d,(540,1010),'FOLLOW  +',int(76*s)+1,ONHI,'hero',stw=0)
SC=[(0,7.0,sc0),(7.0,10.8,sc1),(10.8,16.1,sc2),(16.1,19.1,sc3),(19.1,21.2,sc4),(21.2,25.0,sc5),(25.0,TOT,sc6)];FD_=.45
HITS=[(13.95,.05,18),(18.1,.06,24),(25.45,.04,10),(7.0,.025,0),(10.8,.025,0),(16.1,.025,0),(19.1,.025,0),(21.2,.025,0)]
# ---- chrome ----
def caption(im,t):
    cur=[l for l in LN if l['start']-.05<=t]
    if not cur:return
    l=cur[-1]
    if t>l['end']+.5:return
    ws=l['text'].split();wt=[len(w)+2 for w in ws];tot=sum(wt);a=l['start'];b=l['end'];ends=[];acc=0
    for w in wt:acc+=w;ends.append(a+(b-a)*acc/tot)
    ci=next((i for i,e in enumerate(ends) if t<e),len(ws)-1);c0=ci//3*3;ch=ws[c0:c0+3];d=ImageDraw.Draw(im,'RGBA');k='hero' if CAP=='label' else 'body'
    if CAP=='term':ch=[w.upper() for w in ch]
    sz=92;G=34
    while sum(d.textlength(w,font=F(sz,k)) for w in ch)+G*(len(ch)-1)>800:sz-=4
    st=ends[ci-1] if ci>0 else a
    pops=[(1+.16*max(0,1-(t-st)/.15)) if c0+j==ci else 1 for j in range(len(ch))]
    wl=[d.textlength(w,font=F(sz*p,k)) for w,p in zip(ch,pops)];tw=sum(wl)+G*(len(ch)-1);x=540-tw/2;cy=1440
    if CAP=='label':
        d.rounded_rectangle([x-40+12,cy-85+12,x+tw+40+12,cy+85+12],30,fill=HI);d.rounded_rectangle([x-40,cy-85,x+tw+40,cy+85],30,fill=(17,17,17))
    elif CAP=='term':
        d.rectangle([x-40,cy-80,x+tw+40,cy+80],fill=(3,8,6,235),outline=HI,width=4)
    for j,w in enumerate(ch):
        cur_=c0+j==ci;col=(HI if cur_ else WHT) if CAP!='term' else (HI if not cur_ else None)
        if CAP=='term' and cur_:d.rectangle([x-10,cy-60,x+wl[j]+10,cy+60],fill=HI);col=(0,0,0)
        d.text((x+wl[j]/2,cy),w,font=F(sz*pops[j],k),fill=col,anchor='mm',stroke_width=10 if CAP=='outline' else 0,stroke_fill=(0,0,0));x+=wl[j]+G
def ticker(im,t):
    d=ImageDraw.Draw(im);y0,y1=150,214
    d.rectangle([0,y0,W,y1],fill=(17,17,17) if TN=='paper' else PAN);d.line([0,y0,W,y0],fill=HI,width=3);d.line([0,y1,W,y1],fill=HI,width=3)
    items=SPEC['ticker'];f=F(34,'body');tc=(255,255,255) if TN=='paper' else INK;wd=[d.textlength(a+'  '+b,font=f)+70 for a,b in items];tot=sum(wd);off=(t*130)%tot;x=300-off
    for rep in range(3):
        for (a,b),w in zip(items,wd):
            if -w<x<W:
                d.text((x,(y0+y1)/2),a,font=f,fill=(150,150,150) if TN=='paper' else MUT,anchor='lm');aw=d.textlength(a+'  ',font=f);d.text((x+aw,(y0+y1)/2),b,font=f,fill=tc,anchor='lm')
                bx=x+aw+d.textlength(b,font=f)+22;d.polygon([(bx,y0+38),(bx+12,y0+20),(bx+24,y0+38)],fill=DN if TN!='term' else DN)
            x+=w
    d.rectangle([0,y0+3,290,y1-3],fill=HI);d.text((145,(y0+y1)/2),SPEC['brand'],font=F(36,'hero'),fill=ONHI,anchor='mm')
def zoomcam(im,z):
    if z<=1.001:return im
    return im.transform((W,H),Image.AFFINE,(1/z,0,540*(1-1/z),0,1/z,900*(1-1/z)),resample=Image.BILINEAR)
SCAN=None
def frame(t):
    global SCAN
    im=bgframe(t)
    for a,b,f in SC:
        ta=a-FD_*.6 if a>0 else 0;tb=b+FD_*.6 if b<TOT else TOT+1
        if t<ta or t>tb:continue
        ai=1 if a==0 else eio((t-ta)/FD_);ao=1 if b>=TOT else eio((tb-t)/FD_)
        L=Image.new('RGBA',(W,H),(0,0,0,0));f(L,max(0,t-a));al=min(ai,ao)
        if al<1:L.putalpha(L.getchannel('A').point(lambda v:int(v*al)))
        im.paste(L,(0,DY+int((1-ai)*70-(1-ao)*70)),L)
    pz=sum(P*math.exp(-(t-t0)*7) for t0,P,_ in HITS if t>=t0)
    im=zoomcam(im,1+.012*math.sin(t*.7)+.012+pz)
    ca=sum(18*math.exp(-(t-t0)*9) for t0,P,A in HITS if t>=t0 and A>0)
    if ca>1:
        r,g,b=im.split();im=Image.merge('RGB',(ImageChops.offset(r,int(ca),0),g,ImageChops.offset(b,-int(ca),0)))
    sh=sum(A*math.exp(-(t-t0)*6)*math.sin(t*70) for t0,P,A in HITS if t>=t0 and A>0)
    if abs(sh)>1:im=ImageChops.offset(im,int(sh),int(sh*.6))
    d=ImageDraw.Draw(im);d.rounded_rectangle([60,60,1020,72],6,fill=LINE);d.rounded_rectangle([60,60,60+960*t/TOT,72],6,fill=HI if TN!='paper' else (17,17,17))
    ticker(im,t);caption(im,t)
    d.text((540,1790),SPEC['src'],font=F(28,'body'),fill=MUT,anchor='mm')
    if TN=='term':
        if SCAN is None:
            SCAN=Image.new('RGBA',(W,H),(0,0,0,0));sd=ImageDraw.Draw(SCAN)
            for y in range(0,H,4):sd.line([0,y,W,y],fill=(0,0,0,45))
        im.paste(SCAN,(0,0),SCAN)
    return im
if __name__=='__main__':
    th=sys.argv[1];set_theme(th);a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    if out=='test':
        ts=[float(x) for x in sys.argv[5:]];S=Image.new('RGB',(360*len(ts),640))
        for i,t in enumerate(ts):S.paste(frame(t).resize((360,640),Image.LANCZOS),(360*i,0))
        S.save(f'sheet_{th}.png');sys.exit()
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close();p.wait()

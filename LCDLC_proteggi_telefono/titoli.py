import math,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30
I='/usr/share/fonts/opentype/inter/'
def F(n,s):return ImageFont.truetype(I+n+'.otf',s)
PINK=(249,178,214);CHERRY=(196,30,84);INK=(17,17,17);GOLD=(214,170,38)
def star(d,cx,cy,r,fill,rot=0):
    d.polygon([(cx+(r if i%2==0 else r*.42)*math.sin(rot+i*math.pi/5),cy-(r if i%2==0 else r*.42)*math.cos(rot+i*math.pi/5)) for i in range(10)],fill=fill)
def tw(f,s):return f.getlength(s)
S=2
def note(lines,hl,sel,chars=None,size=62):
    """Card stile Note. lines: righe; hl: righe evidenziate; sel 0..1 avanzamento selezione; chars: lettere gia' scritte"""
    f=F('InterDisplay-Bold',size*S);fh=F('Inter-Medium',25*S);lh=int(size*1.32)*S
    w=int(max(tw(f,l) for l in lines))+150*S;w=max(w,500*S);top=86*S;h=top+lh*len(lines)+48*S;P=40*S
    im=Image.new('RGBA',(w+2*P,h+2*P),(0,0,0,0))
    sh=Image.new('L',im.size,0);ImageDraw.Draw(sh).rounded_rectangle((P,P+8*S,P+w,P+h+8*S),26*S,fill=80);sh=sh.filter(ImageFilter.GaussianBlur(14*S))
    im.paste((60,10,35,255),(0,0),sh);im.putalpha(sh)
    d=ImageDraw.Draw(im);d.rounded_rectangle((P,P,P+w,P+h),26*S,fill=(255,255,255,255))
    x,y=P+30*S,P+46*S
    d.line([(x+10*S,y-10*S),(x,y),(x+10*S,y+10*S)],fill=GOLD,width=4*S,joint='curve');d.text((x+20*S,y),'Note',font=fh,fill=GOLD,anchor='lm')
    X=P+w-44*S;d.ellipse((X-13*S,y-13*S,X+13*S,y+13*S),outline=GOLD,width=3*S)
    for k in(-6,0,6):d.ellipse((X+(k-1.7)*S,y-1.7*S,X+(k+1.7)*S,y+1.7*S),fill=GOLD)
    X-=52*S;d.line([(X-10*S,y-3*S),(X-10*S,y+13*S),(X+10*S,y+13*S),(X+10*S,y-3*S)],fill=GOLD,width=3*S);d.line([(X,y+5*S),(X,y-15*S)],fill=GOLD,width=3*S);d.line([(X-6*S,y-9*S),(X,y-15*S),(X+6*S,y-9*S)],fill=GOLD,width=3*S)
    n=sum(map(len,lines)) if chars is None else chars
    for i,l in enumerate(lines):
        lw=tw(f,l);x0=P+(w-lw)/2;yc=P+top+lh*i+lh/2
        if i in hl and sel>0:
            a,b=x0-16*S,x0-16*S+(lw+32*S)*sel;t,u=yc-lh*.5,yc+lh*.5
            d.rectangle((a,t,b,u),fill=PINK)
            for q,r in((a,t),(b,u)):
                d.line([(q,t),(q,u)],fill=CHERRY,width=3*S);d.ellipse((q-7*S,r-7*S,q+7*S,r+7*S),fill=CHERRY)
        s=l[:max(0,n)];d.text((x0,yc),s,font=f,fill=INK,anchor='lm')
        if chars is not None and 0<=n<=len(l) and n<sum(map(len,lines)):
            q=x0+tw(f,s)+5*S;d.line([(q,yc-size*.55*S),(q,yc+size*.55*S)],fill=CHERRY,width=5*S)
        n-=len(l)
    return im
def bonus():
    f=F('InterDisplay-ExtraBold',118*S);im=Image.new('RGBA',(900*S,420*S),(0,0,0,0))
    def draw(d,off,c,c2,sw=0):
        cx=450*S
        d.text((cx,150*S+off),'bonus',font=f,fill=c,anchor='mm',stroke_width=sw,stroke_fill=c);l=tw(f,'bonus')/2
        d.text((cx,275*S+off),'il ring',font=f,fill=c,anchor='mm',stroke_width=sw,stroke_fill=c)
        for sx,r in((-1,-.2),(1,.2)):star(d,cx+sx*(l+66*S),148*S+off,48*S+sw,c,r)
    g=Image.new('L',im.size,0);draw(ImageDraw.Draw(g),6*S,120,120,12*S);g=g.filter(ImageFilter.GaussianBlur(12*S));im.paste((70,10,40,255),(0,0),g);im.putalpha(g)
    d=ImageDraw.Draw(im);draw(d,0,(255,255,255,255),0,11*S);draw(d,0,CHERRY+(255,),0);return im
def back(t):
    t=min(max(t,0),1);c=1.6;return 1+(c+1)*(t-1)**3+c*(t-1)**2
def ease(t):t=min(max(t,0),1);return 1-(1-t)**3
Q=['Hai ricevuto un telefono','nuovo a Natale?'];QN=sum(map(len,Q))
# inizio, fine, sprite(t), centro x,y, rotazione, stelline
EV=[(0.10,2.66,lambda t:note(Q,{1},ease((t-1.0)/.3),(int(max(0,(t-.12)/.8*QN)) if t<.92 else None),58),540,335,-2,[(-425,-125,34),(430,120,26)]),
    (6.40,9.30,lambda t:note(['1. copricamera'],{0},ease((t-.3)/.3)),540,345,-2,[(-330,-95,30),(345,85,24)]),
    (10.40,13.60,lambda t:note(['2. vetro temperato'],{0},ease((t-.3)/.3)),540,345,2,[(385,-95,30),(-385,85,24)]),
    (17.64,20.60,lambda t:note(['3. cover'],{0},ease((t-.3)/.3)),540,300,-2,[(-300,-95,30),(305,85,24)]),
    (25.62,28.60,lambda t:bonus(),540,1500,-3,[])]
cache={}
def overlay(T):
    out=None
    for k,(a,b,fn,cx,cy,rot,st) in enumerate(EV):
        if not a<=T<b:continue
        t=T-a;q=round(min(t,1.5)*30)
        if (k,q) not in cache:cache.clear();cache[(k,q)]=fn(t)
        sp=cache[(k,q)];sc=.55+.45*back(t/.30);al=min(1,t/.10)
        e=(b-T)/.17
        if e<1:sc*=.75+.25*e;al*=max(0,e)
        r=rot+(1-ease(t/.35))*-5
        m=sp.rotate(r,Image.BICUBIC,expand=True).resize([max(2,int(v*sc/S)) for v in sp.rotate(r,expand=True).size],Image.LANCZOS)
        if al<1:m.putalpha(m.getchannel('A').point(lambda v:int(v*al)))
        out=Image.new('RGBA',(W,H),(0,0,0,0));out.alpha_composite(m,(int(cx-m.width/2),int(cy-m.height/2)))
        for j,(dx,dy,R) in enumerate(st):
            z=back((t-.28-.12*j)/.3) if t>.28+.12*j else 0
            if z<=0:continue
            z*=1+.07*math.sin(t*4+j*2);u=Image.new('RGBA',(R*8,R*8),(0,0,0,0));d=ImageDraw.Draw(u);w=.15*math.sin(t*2.2+j)
            star(d,R*4,R*4,R*2*z+12,(255,255,255,int(255*al)),w);star(d,R*4,R*4,R*2*z,CHERRY+(int(255*al),),w)
            u=u.resize((R*4,R*4),Image.LANCZOS);out.alpha_composite(u,(int(cx+dx-R*2),int(cy+dy-R*2)))
    return out
if __name__=='__main__':
    src,wav,dst=sys.argv[1:4]
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-an','-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',dst],stdin=subprocess.PIPE)
    n=0
    while True:
        b=dec.stdout.read(W*H*3)
        if len(b)<W*H*3:break
        o=overlay(n/FPS)
        if o:
            im=Image.frombytes('RGB',(W,H),b);im.paste(o,(0,0),o);b=im.tobytes()
        enc.stdin.write(b);n+=1
    enc.stdin.close();enc.wait();print('frame',n)

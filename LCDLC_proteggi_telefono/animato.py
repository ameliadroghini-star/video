"""Titolo iniziale animato: una riga per ogni colpo di unghie, stelle che girano. -> anim.mov (80 fotogrammi)"""
import math,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
W,H=1080,1920;C=(255,255,255);OP=1;SZ=146;LH=193
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',SZ*2)
L=['hai ricevuto','un telefono','nuovo','a Natale?'];HIT=[.08,.52,.96,1.34];R=SZ*.56;SW=2*R*.95
def back(t,s=2.2):
    t=max(0,min(1,t))-1;return t*t*((s+1)*t+s)+1
def testo(l):
    w=int(f.getlength(l))+40;m=Image.new('L',(w,SZ*3),0);ImageDraw.Draw(m).text((20,SZ*2),l,font=f,fill=255,anchor='ls');return m
def stella(r,a):
    n=int(r*2.2)+4;m=Image.new('L',(n*4,n*4),0);c=n*2
    ImageDraw.Draw(m).polygon([(c+4*r*(1 if i%2==0 else .4)*math.sin(i*math.pi/5+a),c-4*r*(1 if i%2==0 else .4)*math.cos(i*math.pi/5+a)) for i in range(10)],fill=255)
    return m.resize((n,n),Image.LANCZOS)
T=[testo(l) for l in L]
def put(M,m,cx,cy):M.paste(255,(round(cx-m.width/2),round(cy-m.height/2)),m)
def frame(t):
    M=Image.new('L',(W,H),0);out=max(0,min(1,(t-2.44)/.2))
    for i,l in enumerate(L):
        q=(t-HIT[i]+.034)/.24
        if q<=0:continue
        s=(.45+.55*back(q))*(1-.25*out*out)
        y=930+LH*(i-1.5)+ (1-min(1,q))*40
        w=f.getlength(l)/2;a=SW if i==0 else 0;b=SW if i==3 else 0;x=(W-(a+w+b))/2+a+w/2
        m=T[i];m=m.resize((max(1,round(m.width/2*s)),max(1,round(m.height/2*s))),Image.LANCZOS)
        put(M,m,x,y-SZ*.36*0+(-SZ*.25+SZ*.36)*s)
        k=min(1,q*.6);giro=(1-(1-k)**3)
        puls=1+.09*math.sin((t-HIT[i])*7)
        rr=max(1,R*s*puls);an=-2.2*(1-giro)+.13*math.sin((t-HIT[i])*5)
        if a:put(M,stella(rr,an),x-w/2-R*.95,y)
        if b:put(M,stella(rr,-an),x+w/2+R*.98,y)
    al=OP*(1-out);return M.point(lambda v:int(v*al))
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-c:v','qtrle','anim.mov'],stdin=subprocess.PIPE)
    for n in range(80):
        a=frame(n/30)  # bianco con ombra morbida per leggerlo anche sul tavolo chiaro
        k=a.resize((W//4,H//4))
        o=ImageChops.lighter(k.filter(ImageFilter.GaussianBlur(7)).point(lambda v:min(125,int(v*.75))),k.filter(ImageFilter.GaussianBlur(2)).point(lambda v:int(v*.5))).resize((W,H),Image.BICUBIC)
        im=Image.new('RGBA',(W,H),(20,14,16,0));im.putalpha(o);l=Image.new('RGBA',(W,H),C+(0,));l.putalpha(a);im.alpha_composite(l);p.stdin.write(im.tobytes())
    p.stdin.close();p.wait()

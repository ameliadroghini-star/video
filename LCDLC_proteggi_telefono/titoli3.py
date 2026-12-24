import math,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageChops
W,H,FPS,S=1080,1920,30,2
CHERRY=(190,22,78);OP=.86
F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',s)
def star(d,cx,cy,r):
    d.polygon([(cx+(r if i%2==0 else r*.40)*math.sin(i*math.pi/5),cy-(r if i%2==0 else r*.40)*math.cos(i*math.pi/5)) for i in range(10)],fill=255)
def scritta(lines,size,cy,lead=1.2):
    """Come 'regali di Natale': piatta, trasparente, stella attaccata a inizio e fine"""
    f=F(size*S);lh=size*lead*S;m=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(m);r=size*.56*S;n=len(lines)
    for i,l in enumerate(lines):
        a=2*r*.95 if i==0 else 0;b=2*r*.95 if i==n-1 else 0;w=f.getlength(l)
        x=(W*S-(a+w+b))/2;y=cy*S+lh*(i-(n-1)/2)
        d.text((x+a,y+size*.36*S),l,font=f,fill=255,anchor='ls')
        if a:star(d,x+r*.95,y+size*.02*S,r)
        if b:star(d,x+a+w+r*.98,y+size*.02*S,r)
    return m.resize((W,H),Image.LANCZOS)
EV=[(0.05,2.66,(['hai ricevuto','un telefono nuovo','a Natale?'],104,345)),
    (6.36,9.30,(['1.','copricamera'],138,345)),
    (10.84,13.90,(['2. vetro','temperato'],138,345)),
    (17.64,20.60,(['3. cover'],150,290)),
    (25.62,28.60,(['bonus:','il ring'],138,1430))]
M={}
def overlay(T):
    for k,(a,b,p) in enumerate(EV):
        if a<=T<b:
            if k not in M:M[k]=scritta(*p)
            al=OP*min(1,(T-a+1/30)/.25,(b-T)/.2)
            return M[k].point(lambda v:int(v*al))
if __name__=='__main__':
    src,wav,dst=sys.argv[1:4]
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-an','-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','19','-preset','superfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',dst],stdin=subprocess.PIPE)
    n=0
    while True:
        b=dec.stdout.read(W*H*3)
        if len(b)<W*H*3:break
        o=overlay(n/FPS)
        if o:
            im=Image.frombytes('RGB',(W,H),b);im.paste(CHERRY,(0,0),o);b=im.tobytes()
        enc.stdin.write(b);n+=1
    enc.stdin.close();enc.wait();print('frame',n)

import subprocess,titoli3 as t
from PIL import Image,ImageDraw,ImageFont,ImageFilter
I='/usr/share/fonts/opentype/inter/Inter-'
t.CHERRY=(214,26,90)
m=t.scritta(['hai ricevuto','un telefono','nuovo','a Natale?'],146,930,1.32).point(lambda v:int(v*.86))
o=Image.new('RGBA',(1080,1920),t.CHERRY+(0,));o.putalpha(m);o.save('t0.png')
def small(a,b,y,p,s=112):
    fa=ImageFont.truetype(I+'Bold.otf',s);fb=ImageFont.truetype(I+'Bold.otf',s)
    w=fa.getlength(a)+fb.getlength(b);x=(1080-w)/2
    def dr(im,c):
        d=ImageDraw.Draw(im);d.text((x,y),a,font=fa,fill=c,anchor='ls');d.text((x+fa.getlength(a),y),b,font=fb,fill=c,anchor='ls')
    k=Image.new('L',(1080,1920),0);dr(k,255)
    sh=Image.new('L',k.size,0)
    for r,g in((22,2.0),(5,.8)):
        from PIL import ImageChops
        sh=ImageChops.lighter(sh,k.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(150,int(v*g))))
    im=Image.new('RGBA',k.size,(25,12,18,0));im.putalpha(sh)
    l=Image.new('RGBA',k.size,(255,255,255,0));l.putalpha(k);im.alpha_composite(l);im.save(p)
Y=1520
small('1. ','copricamera',Y,'t1.png');small('2. ','vetro temperato',Y,'t2.png',108);small('3. ','cover',Y,'t3.png');small('bonus: ','ring',Y-60,'t4.png')

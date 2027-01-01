import numpy as np,gzip,sys,json
from PIL import Image, ImageDraw,ImageFont
from scipy import ndimage as nd
def read(k):return np.frombuffer(gzip.open('resources/anel/'+k+'.gz').read(),'u1')
h,w,g=read('plan').reshape(3,2048,2048)
q=read('quart').reshape(96,512,512)
z,x=np.indices((512,512));bi=q[(np.maximum(62,h[2::4,2::4]).astype(int)+64)//4,z,x].repeat(4,0).repeat(4,1)
colors='194587 153c75 233e94 2663a6 3762ad 2167ae 186a99 f8d691 83ab46 aae2fa f3f2ee ecf4fe accbd2 42742e 119bb1 ddeeff 214822 989582 1488ae 3886bb 92c6ea cadce4 bad3d4 edf1f3 e2e1df 687985 90af46 f4fbff 889682 a3877f 416744 296444 70855a 948d80 215644 315747 648839 82ae50 666d35 515a24 8a8b75 497734 1a752d a2b74f ec96b8 995ab2 366a40 498634 40851a cd5322 f1d189 b94721 a6a247 a1a352 9a5324 bfaf49 ac9735'.split()
base=np.array([list(bytes.fromhex(k)) for k in colors])[bi].astype(float)
dy,dx=np.gradient(nd.gaussian_filter(h.astype('f'),1.6))
shade=np.clip(1+dx*.35+dy*.43,.53,1.32)
wet=w>0
base[wet]=np.array([14,69,147])+np.clip((h[wet].astype('f')-35)/27,0,1)[:,None]**2*np.array([30,81,56])
base[wet&(bi==38)]=[67,111,106];base[wet&(bi==39)]=[55,101,98]
base[wet&np.isin(bi,[2,4,9])]=[139,196,236];shade[wet]=1
im=Image.fromarray(np.clip(base*shade[:,:,None],0,255).astype('u1'))
if 'grid' in sys.argv:
 d=ImageDraw.Draw(im,'RGBA');f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
 for i in range(-900,901,100):
  t=i+1024;d.line([t,0,t,2048],(250,250,250,80));d.line([0,t,2048,t],(250,250,250,80))
  for u in [220,1024,1750]:d.text((t,u),str(i),font=f);d.text((u,t),str(i),font=f)
 for nm,x,z,boxes in json.load(open('inputs/structures.json')):
  for a,b,c,k,m,p in boxes:
   if m>=40:d.rectangle((a+1024,c+1024,k+1024,p+1024),outline='red',width=2)
 for ent in json.load(open('inputs/entrances.json')):
  x,y,z=ent['entry'];d.ellipse((x+1017,z+1017,x+1031,z+1031),fill='yellow')
 im=im.resize((1100,1100))
im.save(sys.argv[1])

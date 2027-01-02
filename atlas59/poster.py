from base import *
from functools import lru_cache
D=Path('atlas59'); out=Path('atlas59')
rows=records()
json.dump(rows,open(D/'rows.json','w'),ensure_ascii=False)
@lru_cache(None)
def f(n,b=True,heading=False):
 r='/usr/share/fonts/truetype/artifacts/'+('space-grotesk/SpaceGrotesk' if heading else 'inter/Inter')
 return ImageFont.truetype(r+('_700Bold.ttf' if b else '_400Regular.ttf'),n)
navy='#0a202e';cream='#fff8e4';mint='#77e0c8';muted='#9cbac4';gold='#eec473'
W,H=3300,2890
im=Image.new('RGB',(W,H),navy);d=ImageDraw.Draw(im,'RGBA')
def txt(x,y,s,n=30,col=cream,b=True,anch='lm',heading=False):
 d.text((x,y),str(s),fill=col,font=f(n,b,heading),anchor=anch)
def line(x,y,u,v,c='#38525c',width=2):d.line((x,y,u,v),fill=c,width=width)
x0=106;y0=236;end=x0+2048;bot=y0+2048
txt(98,58,'MINECRAFT JAVA     /     26.4.1                                            CARTA DE BIOMAS      •      V59',26,mint)
txt(96,133,'Anel das Marés',92,cream,True,'lm',True)
txt(end,136,'NÚCLEO   /   2.048 × 2.048 BLOCOS',29,muted,True,'rm')
im.paste(Image.open(D/'core.png'),(x0,y0))
for u in range(-1024,1025,256):
 x=x0+1024+u;y=y0+1024+u
 label=str(u).replace('-','−')
 txt(x,y0-28,label,24,muted,True,'mm');txt(x0-17,y,label,24,muted,True,'rm')
 for k in range(0,2048,15):
  for coord in [(x,y0+k,x,y0+k+6),(x0+k,y,x0+k+6,y)]:
   line(*coord,(231,246,254,83 if u==0 else 42),2)
d.rectangle((x0,y0,end,bot),outline='#7093a0',width=2)
line(end+45,50,end+45,bot)
txt(2250,69,'51 biomas de superfície',54,cream,True,'lm',True)
txt(2250,139,'Cada número indica um ponto do bioma.',33,muted,False)
txt(2250,184,'As cores variam com a inclinação e a profundidade.',32,muted,False)
line(2250,235,3210,235)
i=0
for n,(group,g) in enumerate(groups):
 if n==0:X=2250;Y=298
 if n==3:X=2750;Y=298
 txt(X,Y,group.upper(),27,mint);Y+=64
 for k in g:
  i+=1
  txt(X,Y,'%02d'%i,29,cream)
  d.rounded_rectangle((X+58,Y-17,X+92,Y+17),radius=6,fill='#'+colors[k],outline=(255,255,255,95),width=2)
  font=29
  while f(font,False).getlength(pt[k])>371:font-=1
  txt(X+110,Y,pt[k],font,cream,False)
  Y+=49 if n<3 else 59
 Y+=40
 print(group,Y)
line(2250,2010,3210,2010)
# footer of the key includes a second scale showing the outer sea
thumb=Image.open(D/'world.png').resize((310,310));im.paste(thumb,(2250,2052))
d.rectangle((2327,2129,2483,2285),outline=cream,width=3)
txt(2602,2072,'Oceano externo',38,cream,True,'lm',True)
for j,t in enumerate(['O quadrado claro indica a área ampliada.','O mar alcança ±2.040 em X e Z.','A transição termina em ±2.168.']):txt(2602,2144+47*j,t,28,muted,False)
txt(2602,2335,'V59    /    SEED 26427022',29,mint)
# Move labels away from tiny features, using contrast leads back to the exact pixel.
occupied=[]
for r in rows[:51]:
 x=x0+r['x']+1024;y=y0+r['z']+1024
 k=r['id'];separate=nd.distance_transform_edt(s==k)[(r['z']+1024)//4,(r['x']+1024)//4]<7
 opts=[]
 for radius in ([0] if not separate else [])+[51,64,82,104,129]:
  for theta in np.arange(0,math.pi*2,.261799):
   u=int(x+radius*math.cos(theta));v=int(y+radius*math.sin(theta))
   if not x0+34<u<end-34 or not y0+34<v<bot-34:continue
   if any(math.hypot(a-u,b-v)<61 for a,b in occupied):continue
   if any(math.hypot(x0+1024+q['x']-u,y0+1024+q['z']-v)<43 for q in rows[:51] if q!=r):continue
   cost=radius+(.014*((end+x0)/2-u if x<1100 else u-(end+x0)/2))
   if radius and w[v-y0,u-x0]:cost-=9
   opts.append((cost,u,v))
 _,u,v=min(opts);occupied.append((u,v))
 if (x,y)!=(u,v):
  line(x,y,u,v,navy,7);line(x,y,u,v,cream,3);d.ellipse((x-6,y-6,x+6,y+6),fill=cream,outline=navy,width=3)
 R=24
 d.ellipse((u-R-2,v-R-2,u+R+2,v+R+2),fill=navy,outline=navy,width=2)
 d.ellipse((u-R,v-R,u+R,v+R),fill=navy,outline=cream,width=3)
 txt(u,v,r['n'],24,cream,True,'mm')
# Compass and scale
u=end-83;v=bot-116
txt(u,v-48,'N',31,cream,True,'mm')
d.polygon([(u,v-23),(u-19,v+40),(u,v+22),(u+19,v+40)],fill=cream)
d.polygon([(u,v-23),(u,v+22),(u+19,v+40)],fill=mint)
txt(x0,2360,'X aumenta para leste     →        Z aumenta para o sul     ↓',27,muted,False)
txt(end-390,2363,'256 blocos',28,cream,True,'mm')
for j in range(4):d.rectangle((end-256+64*j,2350,end-192+64*j,2372),fill=cream if j%2==0 else navy,outline=cream,width=2)
line(105,2430,3210,2430)
txt(104,2498,'5 biomas subterrâneos',48,cream,True,'lm',True)
txt(3210,2498,'Projeções do subsolo do anel. As coordenadas indicam o bioma e podem ficar dentro da rocha.',29,muted,False,'rm')
# Use a separate projection per cave biome, keeping overlapping layers visible.
for j,r in enumerate(rows[-5:]):
 x=107+j*632
 shade=np.array(Image.open(D/'core.png').resize((512,512)),dtype='f')
 shade=shade*.30+np.array([2,13,23])
 mask=(Q==r['id']).any(0)
 assert mask[(r['z']+1024)//4,(r['x']+1024)//4]
 shade[mask]=pal[r['id']]
 mi=Image.fromarray(shade.astype('u1')).resize((234,234),Image.Resampling.LANCZOS)
 im.paste(mi,(x,2580))
 d.rectangle((x,2580,x+234,2814),outline='#426776',width=2)
 u=x+(r['x']+1024)*234/2048
 v=2580+(r['z']+1024)*234/2048
 d.ellipse((u-10,v-10,u+10,v+10),outline=cream,width=3)
 x+=258
 txt(x,2604,'C'+r['n'],28,'#'+r['c'] if j!=1 else '#4fced1')
 label=r['name'].replace(' de espeleotemas',' de\nespeleotemas').replace(' exuberantes','\nexuberantes')
 for n,t in enumerate(label.splitlines()):txt(x,2665+n*37,t,31,cream)
 txt(x,2781,'   '.join(k.upper()+' '+str(r[k]).replace('-','−') for k in 'xyz'),24,muted,False)
im.save('dist/Anel_v59_Biomas.png')
im.resize((1320,1156),Image.Resampling.LANCZOS).save(D/'prev.png')

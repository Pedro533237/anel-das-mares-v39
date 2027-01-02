from pathlib import Path
import numpy as np,gzip,json,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
p=Path('.')
def grid(k):return np.frombuffer(gzip.open(p/f'resources/anel/{k}.gz').read(),'u1')
h,w,_=grid('plan').reshape(3,2048,2048)
Q=grid('quart').reshape(96,512,512);s=Q[31];names=[n.split(':')[-1] for n in (p/'resources/anel/names.txt').read_text().splitlines()]
groups=[
('Neve e montanhas',[12,11,22,23,24,27,30,32,40,33]),
('Florestas e campos',[31,34,35,13,8,21,41,16,28,36,44,37,26,43]),
('Selvas e áreas úmidas',[42,47,48,38,39]),
('Terras secas',[50,52,56,53,49,51,54]),
('Ilha, rios e praias',[45,19,9,7,10,17]),
('Oceano',[5,1,3,0,4,2,18,6,14])]
ids=sum([g[1] for g in groups],[])
assert set(ids)==set(np.unique(s))
pt='Oceano frio profundo|Oceano profundo|Oceano congelado profundo|Oceano frio|Oceano congelado|Oceano|Oceano morno profundo|Praia|Floresta florida|Rio congelado|Praia nevada|Planície nevada|Taiga nevada|Floresta|Oceano quente|Picos de gelo|Floresta escura|Costa rochosa|Oceano morno|Rio|Cavernas de gelo|Floresta de bétulas|Bosque nevado|Encostas nevadas|Picos pontiagudos|Deep Dark|Planície|Picos congelados|Jardim pálido|Cavernas de espeleotemas|Floresta ventosa|Taiga|Colinas ventosas|Picos rochosos|Taiga de pinheiros antigos|Taiga de abetos antigos|Dappled Forest|Prado|Pântano|Manguezal|Colinas de cascalho|Bétulas antigas|Selva|Planície de girassóis|Cerejeiral|Campos de cogumelos|Cavernas exuberantes|Selva esparsa|Selva de bambu|Terras áridas|Deserto|Terras áridas erodidas|Savana|Savana ventosa|Terras áridas arborizadas|Cavernas de enxofre|Planalto de savana'.split('|')
colors='183967 113356 405e99 255685 658ec4 19557a 125574 f7d990 93b74f 8ad4ed f0eae0 e5f2fb 89b6bf 428241 009da5 ddfaff 204b36 a5a197 187891 3aa7d5 94dffd 75a95b c1d9df e9eff2 b2bec9 178e94 9abb57 f9fbff a5ada7 bd8064 456b50 235e4c 718669 908981 1a4b42 2f7567 c88327 9aca7d 566737 2d5d47 797777 559147 187037 d5c34a e595ad 9e60ab 6acc53 57a341 3c8c26 cb5e32 edc97b ec8241 a9a345 8c883e 895431 cbb352 b29448'.split()
pal=np.array([list(bytes.fromhex(c))for c in colors],dtype='f')
assert len(pt)==len(names)==len(colors)==57
struct='ancient_city=Cidade ancestral;igloo=Iglu;trail_ruins=Ruínas de trilha;village_taiga=Vila da taiga;abandoned_camp_taiga=Acampamento da taiga;shipwreck=Naufrágio;abandoned_camp_cherry_grove=Acampamento das cerejeiras;abandoned_camp_pale_garden=Acampamento do jardim;mineshaft=Mina abandonada;jungle_pyramid=Templo da selva;ocean_ruin_cold=Ruínas frias;village_plains=Vila da planície;stronghold=Fortaleza do End;ruined_portal_ocean=Portal em ruínas no mar;buried_treasure=Tesouro enterrado;monument=Monumento oceânico;village_snowy=Vila nevada;desert_pyramid=Pirâmide do deserto;village_desert=Vila do deserto;shipwreck_beached=Naufrágio na praia;pillager_outpost=Posto de saqueadores;village_savanna=Vila da savana;mineshaft_mesa=Mina das terras áridas;trial_chambers=Câmaras de desafio;mansion=Mansão do bosque;abandoned_camp_dappled_forest=Acampamento da floresta;ruined_portal=Portal em ruínas;swamp_hut=Cabana da bruxa;abandoned_camp_sparse_jungle=Acampamento da selva;ocean_ruin_warm=Ruínas quentes'
struct=dict(a.split('=') for a in struct.split(';'))
structures=json.loads((p/'inputs/structures.json').read_text());entrances=json.loads((p/'inputs/entrances.json').read_text())
underground=('ancient_city','stronghold','mineshaft','mineshaft_mesa','trial_chambers','trail_ruins')
def select(mask):
 d=nd.distance_transform_edt(np.pad(mask,1))[1:-1,1:-1]; j,i=np.unravel_index(np.argmax(d),d.shape)
 return int(i)*4-1022,int(j)*4-1022
def records():
 a=[]
 for j,k in enumerate(ids):
  x,z=select(s==k)
  a.append(dict(t='B',n=f'{j+1:02}',id=k,name=pt[k],desc=names[k],x=x,z=z,c=colors[k]))
 for j,(k,x,z,bb) in enumerate(structures):
  a.append(dict(t='S',n=f'{j+1:02}',name=struct[k],desc=k,x=x,z=z,c='e7af57' if k not in underground else 'd598f2'))
 for j,r in enumerate(entrances):
  x,y,z=r['entry']
  a.append(dict(t='E',n=f'{j+1:02}',name='Entrada · '+pt[s[(z+1024)//4,(x+1024)//4]],desc='Destino  '+' / '.join(map(str,r['cave'])),x=x,z=z,y=y,c='34d4bf'))
 for j,k in enumerate([20,25,29,46,55]):
  depth=(Q==k).sum(0);l,i=np.unravel_index(depth.argmax(),depth.shape);y=np.flatnonzero(Q[:,l,i]==k)
  a.append(dict(t='C',n=f'{j+1:02}',name=pt[k],desc=names[k],id=k,x=int(i)*4-1022,z=int(l)*4-1022,y=int(y[len(y)//2])*4-62,c=colors[k]))
 return a
def make():
 rng=np.random.default_rng(26427022)
 b=np.fromfile('atlas59/surface.raw','u1').reshape(2048,2048);a=pal[b]
 water=w>0
 depth=(62-h.astype('f')).clip(0,42)
 dy,dx=np.gradient(nd.gaussian_filter(h.astype('f'),1.35))
 light=np.clip((1.0+.55*dx+.69*dy)/np.sqrt(1+.52*dx**2+.52*dy**2),.37,1.45)
 light[water]=1
 light+=rng.standard_normal(b.shape,dtype='f')*np.where(water,.009,.042)
 light[~water&(h%12==0)]*=.93
 a[water]+=np.exp(-depth[water]/7)[:,None]*[19,64,59]
 a[water&np.isin(b,[2,4,9])]+=np.array([48,60,51])
 a[water&(depth<2)]*=1.10
 a*=light[:,:,None]
 im=Image.fromarray(a.clip(0,255).astype('u1'));im.save('atlas59/core.png');im.resize((730,730)).save('atlas59/look.png')
 raw=np.fromfile('atlas59/sea.raw','u1').reshape(2041,2041,2)
 z,k=raw[:,:,0].astype('f'),raw[:,:,1]
 sea=pal[k]+np.exp((z.clip(0,62)-59)/10)[:,:,None]*[24,58,51]
 sea+=np.isin(k,[2,4])[:,:,None]*[41,55,49]
 globe=Image.fromarray(sea.clip(0,255).astype('u1'));globe.paste(im.resize((1024,1024)),(508,508));globe.save('atlas59/world.png')
 json.dump(records(),open('atlas59/rows.json','w'),ensure_ascii=False)
if __name__=='__main__':make()
if __name__=='__main__':
    surface=np.fromfile('atlas59/surface.raw','u1').reshape(2048,2048)
    assert set(np.unique(surface))==set(ids)
    assert set(np.unique(Q))==set(ids)|{20,25,29,46,55}
    for r in json.load(open('atlas59/rows.json')):
        x,z=r['x']+1024,r['z']+1024
        if r['t']=='B':assert surface[z,x]==r['id'],r
        if r['t']=='C':assert Q[(r['y']+64)//4,z//4,x//4]==r['id'],r

from base import *
from io import BytesIO
import base64
D=Path('atlas56')
def encode(b):return base64.b64encode(b).decode()
def photo(im,lossless=False):
 b=BytesIO();im.save(b,'WEBP',lossless=lossless,quality=92,method=4)
 return 'data:image/webp;base64,'+encode(b.getvalue())
rows=json.load(open(D/'rows.json'))
for r in rows:
 if r['t']=='E' and int(r['n']) in (3,4,6,13):r['desc']+=' · Continuação não confirmada'
raw=np.fromfile(D/'sea.raw','u1').reshape(2041,2041,2)
page=(D/'map.html').read_text()
for key,value in [('CORE',photo(Image.open(D/'core.png'))),('WORLD',photo(Image.open(D/'world.png'))),('ROWS',rows),('NAMES',pt),('GRID',encode((D/'surface.raw').read_bytes())),('SEA',encode(raw[::2,::2,1].tobytes())),('CAVES',encode(np.where(np.isin(Q,[20,25,29,46,55]),Q,0).max(0).tobytes()))]:
 page=page.replace('@@'+key+'@@',json.dumps(value,ensure_ascii=False))
Path('atlas56/Anel_v56_Atlas.html').write_text(page)

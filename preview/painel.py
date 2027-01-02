"""Painel de três vistas dos blocos, a partir das saídas de picos.sh."""
from PIL import Image,ImageDraw,ImageFont
import sys
from pathlib import Path
p=Path(sys.argv[1])
dark='#0d2026';mint='#90e8cd'
board=Image.new('RGB',(1504,1360),dark)
d=ImageDraw.Draw(board)
def label(x,y,t,n,color,anchor='lm'):
 f=ImageFont.truetype('/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf',n)
 d.text((x,y),t,fill=color,font=f,anchor=anchor)
label(32,43,'Anel das Marés',36,'white')
label(1472,43,'V58    /    JAVA 26.4.1',20,mint,'rm')
board.paste(Image.open(p/'selva.png').crop((0,55,1440,785)),(32,86))
label(32,851,'01    Picos rochosos da selva',25,'white')
label(1472,851,'CUME MAIS ALTO    /    Y 181',19,mint,'rm')
for name,x,caption in [('taiga',32,'02    Serra junto à taiga'),('litoral',762,'03    Costa das Badlands')]:
 board.paste(Image.open(p/(name+'.png')).resize((710,400),Image.Resampling.LANCZOS),(x,886))
 label(x,1320,caption,24,'white')
board.save(sys.argv[2],quality=94,subsampling=0)

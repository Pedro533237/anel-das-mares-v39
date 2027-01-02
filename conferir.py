"""Compara o conteúdo do JAR sem considerar as datas do arquivo ZIP."""
from pathlib import Path
import hashlib,sys,zipfile
base=Path(__file__).resolve().parent
p=Path(sys.argv[1]) if len(sys.argv)>1 else base/'Anel_das_Mares_v58.jar'
original={line.split('  ',1)[1]:line.split('  ',1)[0] for line in (base/'referencia.sha256').read_text().splitlines()}
with zipfile.ZipFile(p) as z:
    names=[k for k in z.namelist() if not k.endswith('/')]
    if len(set(names))!=len(names):raise SystemExit("Nomes duplicados no JAR")
    actual={name:hashlib.sha256(z.read(name)).hexdigest() for name in names}
errors=sorted(k for k in original.keys()|actual.keys() if actual.get(k)!=original.get(k))
if errors:raise SystemExit("Diferenças em "+", ".join(errors))
print(f"OK. Os {len(names)} arquivos internos coincidem com a v58.")

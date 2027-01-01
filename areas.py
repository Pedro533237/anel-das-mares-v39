import json,sys
from pathlib import Path
areas=[(-65,-65,64,64)]
for name,x,z,b in json.loads((Path(__file__).parent/'inputs/structures.json').read_text()):
    if -1024<=x<1024 and -1024<=z<1024:continue
    areas.append((x//16-1,z//16-1,x//16+1,z//16+1))
areas.extend([(-82,4,-79,5),(75,0,76,1)])
areas.extend([(-74,-1,-66,1),(65,-1,73,1),(-1,-74,1,-66),(-1,65,1,73)])
areas.extend([(126,-1,140,1),(-141,-1,-127,1),(-1,126,1,140),(-1,-141,1,-127)])
if __name__=='__main__':
    if sys.argv[1]=='-1':areas.reverse()
    print(' '.join(','.join(map(str,r)) for r in areas))

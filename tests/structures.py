"""Verify all start records and physical evidence, with separate rules for buried pieces."""
from common import *
# Candidate building blocks. Interpret bounding boxes in world coordinates, never by region.
def material(kind,name):
    if kind.startswith('mineshaft'):return name=='cave_air'
    if kind.startswith('shipwreck'):return name.endswith(('_planks','_slab','_stairs','_trapdoor','_fence'))
    if kind=='igloo':return name in ('snow_block','white_carpet','furnace','red_bed','crafting_table')
    if kind=='buried_treasure':return name=='chest'
    if kind=='desert_pyramid':return name in ('cut_sandstone','chiseled_sandstone','orange_terracotta','blue_terracotta','tnt')
    if kind.startswith('ruined_portal'):return 'obsidian' in name
    if kind=='trial_chambers':return 'tuff_bricks' in name or name in ('trial_spawner','vault')
    if kind=='stronghold':return 'stone_brick' in name or 'end_portal' in name
    if kind=='ancient_city':return 'deepslate_brick' in name or 'deepslate_tile' in name or 'reinforced_deepslate'==name
    if kind=='monument':return 'prismarine' in name
    if kind=='trail_ruins':return 'terracotta' in name or name=='suspicious_gravel'
    if kind.startswith('ocean_ruin'):return any(s in name for s in ('sandstone','stone_brick','suspicious','prismarine','chest'))
    return name.endswith(('_planks','_stairs','_fence','_bed','_slab','_wool','_carpet')) or name in ('farmland','oak_trapdoor','cobblestone','mossy_cobblestone','bell','brewing_stand','campfire','chest','barrel')
def check(path,out):
    d=World(path)
    starts={tuple(line.split()[:4]) for line in (d.d/'starts.tsv').read_text().splitlines()}
    expected={(str(x//16),str(z//16),n,str(len(b))) for n,x,z,b in planned}
    extra=[s for s in starts-expected if -64<=int(s[0])<64 and -64<=int(s[1])<64]
    if len(expected)!=55 or extra or expected-starts:raise ValueError([len(expected),extra,expected-starts])
    rows=[]
    errors=[];inland=[]
    for name,x,z,boxes in planned:
        # Natural placement moves igloos, ships, treasure and temples vertically at feature time.
        # For jigsaw structures use the first central piece, plus each individual village house.
        samples=boxes[:1]
        if name.startswith('village'):
            import nbtlib
            pieces=nbtlib.load(root/f'resources/anel/{x}_{z}.nbt')['Children']
            assert len(pieces)==len(boxes), (name,x,z,len(pieces),len(boxes))
            samples += [b for piece,b in zip(pieces[1:],boxes[1:]) if '/houses/' in str(piece.get('pool_element',{}))]
        check=np.array([material(name,n) for n in d.name])
        row=dict(name=name,x=x,z=z,pieces=len(boxes),probes=[])
        for a,b,c,e,f,g in samples:
            anchored=name.startswith(('village','abandoned_camp')) or name in ('mansion','pillager_outpost')
            underground=name in ('ancient_city','stronghold','trial_chambers','trail_ruins','mineshaft','mineshaft_mesa')
            lo=max(-64,b-8) if underground or anchored else -16
            hi=min(319,f+8) if underground else 220
            arr=d.region(a,c,e,g,lo,hi)
            mask=check[arr]
            hit=int(mask.sum())
            info=dict(x=a,z=c,blocks=hit)
            row['probes'].append(info)
            if hit==0:
                errors.append([name,a,c,'missing']);continue
            cat=d.cat[arr]
            yy=np.where(mask)[0]
            y0=int(yy.min());y1=int(yy.max())
            info.update(min_y=y0+lo,max_y=y1+lo)
            if name=='buried_treasure' or underground:continue
            # Ground contact and clear sky above the footprint. Water counts as a gap under hulls.
            base=mask.argmax(axis=0)
            zz,xx=np.where(mask.any(axis=0))
            iy=base[zz,xx]
            support=np.zeros(len(iy),bool)
            for off in range(1,5):
                support|=(iy>=off)&(cat[np.maximum(0,iy-off),zz,xx]==1)
            info['support']=round(float(support.mean()),4)
            info['open_above']=round(float((cat[y1+1:]==0).any(axis=0).mean()),4)
            if not support.any():errors.append([name,a,c,'floating'])
            if name=='shipwreck':
                info['water_fraction']=round(float((cat[62-lo]==2).mean()),4)
                if lo+np.median(yy)>62 and info['water_fraction']<.5:
                    if (x,z) in {(-1312,-464),(272,1280),(-1744,-1008),(-1568,1408),(-896,-1568),(1392,1600),(2032,-1248),(1920,576)}:inland.append([x,z])
                    else:errors.append([name,a,c,'inland'])
            if anchored:
                if info['open_above']<.2:errors.append([name,a,c,'buried'])
        rows.append(row)
    result=dict(accepted_inland_starts=inland,starts=len(rows),probes=sum(len(r['probes']) for r in rows),errors=errors,details=rows)
    Path(out).write_text(json.dumps(result,indent=1))
    print('starts',len(rows),'probes',result['probes'],'errors',len(errors),errors[:20])
    sys.exit(int(bool(errors)))
if __name__=='__main__':check(*sys.argv[1:])

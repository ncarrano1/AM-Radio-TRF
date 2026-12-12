import uuid
exec(open('gndvia.py').read().split("root=parse(s)")[0])
P='am_trf_radio.kicad_pcb'
s=open(P).read()
root=parse(s)
# 1) shrink reference designators on silk to 0.8 mm
edits=[]
for it in root[1]:
    if it[0]=='L' and head(it)=='footprint':
        for pr in kids(it,'property'):
            v=vals(pr)
            if v[0]=='Reference' and vals(kid(pr,'layer'))[0]=='F.SilkS':
                a,b=pr[2],pr[3]
                blk=s[a:b]
                nb=blk.replace('(size 1 1)','(size 0.8 0.8)').replace('(thickness 0.15)','(thickness 0.12)')
                if nb!=blk: edits.append((a,b,nb))
for a,b,nb in sorted(edits,reverse=True):
    s=s[:a]+nb+s[b:]
print('refs shrunk:',len(edits))
U=lambda: str(uuid.uuid4())
W=0.15
def rect(x1,y1,x2,y2):
    return f'\t(gr_rect\n\t\t(start {x1} {y1})\n\t\t(end {x2} {y2})\n\t\t(stroke\n\t\t\t(width {W})\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{U()}")\n\t)\n'
def poly(pts):
    p=' '.join(f'(xy {x} {y})' for x,y in pts)
    return f'\t(gr_poly\n\t\t(pts\n\t\t\t{p}\n\t\t)\n\t\t(stroke\n\t\t\t(width {W})\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{U()}")\n\t)\n'
def text(t,x,y,h=0.8,ang=0,just='left bottom'):
    th=0.15 if h>=0.8 else 0.12
    return f'\t(gr_text "{t}"\n\t\t(at {x} {y} {ang})\n\t\t(layer "F.SilkS")\n\t\t(uuid "{U()}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {h} {h})\n\t\t\t\t(thickness {th})\n\t\t\t\t(bold yes)\n\t\t\t)\n\t\t\t(justify {just})\n\t\t)\n\t)\n'
out=''
# six-block grid: left col x 9-23.5, mid col x 24.5-40, right col x 41-57.5 ; rows y 3.8-18 / 18.8-32.3
L1,L2=9.0,23.5; M1,M2=24.5,40.0; A1,A2=41.0,57.5
T1,T2=3.8,17.4; B1,B2=18.8,32.3
H=0.8
out+=rect(L1,T1,L2,T2)+text('ENVELOPE DETECTOR',L1+0.4,T1-0.35,H)
out+=rect(L1,B1,L2,B2)+text('RF AMPLIFIER',L1+0.4,B1-0.3,H)
out+=rect(M1,T1,M2,T2)+text('VOLUME',M1+0.4,T1-0.35,H)
out+=rect(M1-0.4,B1,M2,B2)+text('POWER',M1+0.4,B1-0.3,H)
out+=rect(A1,3.3,A2,27.0)+text('AUDIO AMPLIFIER',A1+0.4,2.95,H)
# terminal pin labels (just above the terminal bodies, y=33.3 baseline)
for x,t in [(10,'GND'),(13.5,'ANT'),(17,'LK1'),(20.5,'LK2'),(26,'GND'),(29.5,'TUNE'),(35,'GND'),(38.5,'+9V')]:
    out+=text(t,x,33.5,0.8,0,'bottom')
# speaker (right edge, J3 body y 16.75-23.75)
out+=text('SPKR',61.0,15.2,0.8,0,'bottom')+text('GND',61.0,16.3,0.8,0,'bottom')
out+=text('SPK+',61.0,25.2,0.8,0,'bottom')
# title block, bottom right
out+=text('AM Radio Receiver',42.0,36.3,1.1)
out+=text('REV A',42.0,39.7,0.8)
idx=s.rfind('\n\t(zone')
if idx<0: idx=s.rfind('\n)')
s=s[:idx+1]+out+s[idx+1:]
open(P,'w').write(s)
print('silk added')

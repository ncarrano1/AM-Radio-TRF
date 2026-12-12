import re, math, uuid, sys
P='am_trf_radio.kicad_pcb'
s=open(P).read()

# --- minimal s-expression parser that keeps spans ---
def parse(s):
    i=0; n=len(s); stack=[[]]; starts=[]
    while i<n:
        c=s[i]
        if c=='(':
            stack.append([]); starts.append(i); i+=1
        elif c==')':
            node=stack.pop(); st=starts.pop()
            stack[-1].append(('L',node,st,i+1)); i+=1
        elif c=='"':
            j=i+1
            while s[j]!='"':
                if s[j]=='\\': j+=1
                j+=1
            stack[-1].append(('S',s[i+1:j])); i=j+1
        elif c.isspace(): i+=1
        else:
            j=i
            while j<n and not s[j].isspace() and s[j] not in '()': j+=1
            stack[-1].append(('A',s[i:j])); i=j
    return stack[0][0]
def head(nd): return nd[1][0][1] if nd[0]=='L' and nd[1] and nd[1][0][0] in 'AS' else None
def kids(nd,name): return [k for k in nd[1] if k[0]=='L' and head(k)==name]
def kid(nd,name):
    k=kids(nd,name); return k[0] if k else None
def vals(nd): return [k[1] for k in nd[1][1:] if k[0] in 'AS']

root=parse(s)
# board items
segs=[];vias=[];pads=[]
remove_spans=[]
for it in root[1]:
    if it[0]!='L': continue
    h=head(it)
    if h=='segment':
        st=list(map(float,vals(kid(it,'start'))));en=list(map(float,vals(kid(it,'end'))))
        w=float(vals(kid(it,'width'))[0]);ly=vals(kid(it,'layer'))[0];net=vals(kid(it,'net'))[0]
        if net=='GND' and ly=='F.Cu': remove_spans.append((it[2],it[3])); continue
        segs.append((st,en,w,ly,net))
    elif h=='via':
        at=list(map(float,vals(kid(it,'at'))));sz=float(vals(kid(it,'size'))[0]);net=vals(kid(it,'net'))[0]
        if net=='GND': remove_spans.append((it[2],it[3])); continue
        vias.append((at,sz,net))
    elif h=='footprint':
        ref=None
        for pr in kids(it,'property'):
            v=vals(pr)
            if v[0]=='Reference': ref=v[1]
        fa=list(map(float,vals(kid(it,'at')))); fx,fy=fa[0],fa[1]; fr=fa[2] if len(fa)>2 else 0
        th=math.radians(fr)
        for pd in kids(it,'pad'):
            v=vals(pd); num=v[0]; ptype=v[1]
            pa=list(map(float,vals(kid(pd,'at')))); px,py=pa[0],pa[1]; pang=pa[2] if len(pa)>2 else 0
            ax=fx+px*math.cos(th)+py*math.sin(th); ay=fy-px*math.sin(th)+py*math.cos(th)
            sx,sy=map(float,vals(kid(pd,'size'))[:2])
            if round(pang)%180==90: sx,sy=sy,sx
            netk=kid(pd,'net'); net=vals(netk)[0] if netk else ''
            lys=vals(kid(pd,'layers'))
            tht=ptype in('thru_hole','np_thru_hole')
            pads.append(dict(ref=ref,num=num,x=ax,y=ay,sx=sx,sy=sy,net=net,tht=tht,lys=lys,ptype=ptype))

def seg_pt_dist(p,a,b):
    ax,ay=a;bx,by=b;px,py=p
    dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
def box_pt_dist(p,c,sx,sy):
    dx=max(abs(p[0]-c[0])-sx/2,0);dy=max(abs(p[1]-c[1])-sy/2,0);return math.hypot(dx,dy)
def seg_seg_dist(a,b,c,d):
    # sample-based conservative
    best=1e9
    for k in range(21):
        t=k/20;p=(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))
        best=min(best,seg_pt_dist(p,c,d))
    for k in range(21):
        t=k/20;p=(c[0]+t*(d[0]-c[0]),c[1]+t*(d[1]-c[1]))
        best=min(best,seg_pt_dist(p,a,b))
    return best
def seg_box_dist(a,b,c,sx,sy):
    return min(box_pt_dist((a[0]+t/30*(b[0]-a[0]),a[1]+t/30*(b[1]-a[1])),c,sx,sy) for t in range(31))

CL=0.3; VR=0.4; SW=0.6/2; EDGE=1.0
mh=[(3.5,3.5),(62.5,3.5),(3.5,38.5),(62.5,38.5)]
newvias=[]
def via_ok(v,ownpad):
    x,y=v
    if x<EDGE or y<EDGE or x>66-EDGE or y>42-EDGE: return False
    if any(math.hypot(x-m[0],y-m[1])<1.6+VR+0.5 for m in mh): return False
    for (st,en,w,ly,net) in segs:
        if seg_pt_dist(v,st,en)<w/2+VR+CL: return False
    for (at,sz,net) in vias:
        if math.hypot(x-at[0],y-at[1])<sz/2+VR+CL: return False
    for nv in newvias:
        if math.hypot(x-nv[0],y-nv[1])<2*VR+CL: return False
    for p in pads:
        if p is ownpad: continue
        if p['net']=='GND' and not p['tht']:
            if box_pt_dist(v,(p['x'],p['y']),p['sx'],p['sy'])<VR+0.2: return False
            continue
        if p['net']=='GND' and p['tht']: 
            if box_pt_dist(v,(p['x'],p['y']),p['sx'],p['sy'])<VR+0.2: return False
            continue
        if box_pt_dist(v,(p['x'],p['y']),p['sx'],p['sy'])<VR+CL: return False
    return True
def stub_ok(a,b,ownpad):
    for (st,en,w,ly,net) in segs:
        if ly!='F.Cu': continue
        if seg_seg_dist(a,b,st,en)<w/2+SW+CL: return False
    for p in pads:
        if p is ownpad or p['net']=='GND': continue
        if 'F.Cu' not in p['lys'] and '*.Cu' not in p['lys'] and not p['tht']: continue
        if seg_box_dist(a,b,(p['x'],p['y']),p['sx'],p['sy'])<SW+CL: return False
    return True

targets=[p for p in pads if p['net']=='GND' and not p['tht']]
added=[];failed=[]
dirs=[(1,0),(-1,0),(0,1),(0,-1),(0.707,0.707),(-0.707,0.707),(0.707,-0.707),(-0.707,-0.707)]
for p in targets:
    done=False
    for dist in [0.9,1.1,1.3,1.6,2.0,2.5,3.0]:
        for d in dirs:
            ex=p['sx']/2*abs(d[0])+p['sy']/2*abs(d[1])
            v=(round(p['x']+d[0]*(ex+dist*0+VR+0.25+ (dist-0.9)),4), round(p['y']+d[1]*(ex+VR+0.25+(dist-0.9)),4))
            if via_ok(v,p) and stub_ok((p['x'],p['y']),v,p):
                newvias.append(v); added.append((p['ref'],p['num'],v)); done=True; break
        if done: break
    if not done: failed.append((p['ref'],p['num']))

out=''
for ref,num,v in added:
    pd=[p for p in targets if p['ref']==ref and p['num']==num][0]
    out+=f'''\t(segment\n\t\t(start {round(pd['x'],4)} {round(pd['y'],4)})\n\t\t(end {v[0]} {v[1]})\n\t\t(width 0.6)\n\t\t(layer "F.Cu")\n\t\t(net "GND")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'''
    out+=f'''\t(via\n\t\t(at {v[0]} {v[1]})\n\t\t(size 0.8)\n\t\t(drill 0.4)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'''
print("removed GND F.Cu segs+GND vias:",len(remove_spans))
print("added:",added)
print("failed:",failed)
if '--write' in sys.argv:
    for a,b in sorted(remove_spans,reverse=True):
        # also eat leading whitespace/newline
        a2=a
        while a2>0 and s[a2-1] in ' \t': a2-=1
        if s[b:b+1]=='\n': b+=1
        s=s[:a2]+s[b:]
    idx=s.rfind('\n\t(zone')
    if idx<0: idx=s.rfind('\n)')
    s=s[:idx+1]+out+s[idx+1:]
    open(P,'w').write(s); print("written")

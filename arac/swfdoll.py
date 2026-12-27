# -*- coding: utf-8 -*-
"""Stardoll doll SWF -> dizayn verisi (JSON). Kullanim: swfdoll.py <id> <swf> """
import sys, zlib, struct, json

TAGN = {0:"End",1:"ShowFrame",2:"DefineShape",4:"PlaceObject",9:"SetBackgroundColor",
 11:"DefineText",20:"DefineBitsLossless",21:"DefineBitsJPEG2",22:"DefineShape2",
 24:"Protect",26:"PlaceObject2",32:"DefineShape3",35:"DefineBitsJPEG3",
 36:"DefineBitsLossless2",39:"DefineSprite",43:"FrameLabel",
 56:"ExportAssets",69:"FileAttributes",73:"DefineFontAlignZones",74:"CSMTextSettings",
 75:"DefineFont3",76:"SymbolClass",82:"DoABC",83:"DefineShape4",86:"SceneAndFrameLabel",
 88:"DefineFontName",70:"PlaceObject3"}

class R:
    def __init__(s,b): s.b=b; s.i=0; s.bit=0
    def u8(s): v=s.b[s.i]; s.i+=1; return v
    def u16(s): v=struct.unpack_from('<H',s.b,s.i)[0]; s.i+=2; return v
    def i16(s): v=struct.unpack_from('<h',s.b,s.i)[0]; s.i+=2; return v
    def u32(s): v=struct.unpack_from('<I',s.b,s.i)[0]; s.i+=4; return v
    def fixed8(s): v=s.i16(); return v/256.0
    def align(s):
        if s.bit: s.bit=0; s.i+=1
    def ub(s,n):
        v=0
        for _ in range(n):
            byte=s.b[s.i]
            v=(v<<1)|((byte>>(7-s.bit))&1)
            s.bit+=1
            if s.bit==8: s.bit=0; s.i+=1
        return v
    def sb(s,n):
        v=s.ub(n)
        if n and (v>>(n-1))&1: v-=(1<<n)
        return v
    def fb(s,n): return s.sb(n)/65536.0
    def rect(s):
        s.align(); n=s.ub(5)
        r=[s.sb(n) for _ in range(4)]; s.align(); return r
    def cstr(s):
        j=s.b.index(b'\x00',s.i); raw=s.b[s.i:j]; s.i=j+1
        try: return raw.decode('utf-8')
        except UnicodeDecodeError: return raw.decode('cp1252','replace')
    def matrix(s):
        s.align(); sx=sy=1.0; r0=r1=0.0
        if s.ub(1):
            n=s.ub(5); sx=s.fb(n); sy=s.fb(n)
        if s.ub(1):
            n=s.ub(5); r0=s.fb(n); r1=s.fb(n)
        n=s.ub(5); tx=s.sb(n); ty=s.sb(n); s.align()
        return dict(scaleX=round(sx,4),scaleY=round(sy,4),rot0=round(r0,4),rot1=round(r1,4),
                    txTwips=tx,tyTwips=ty,xPx=round(tx/20.0,2),yPx=round(ty/20.0,2))

def body(raw):
    if raw[:3]==b'CWS': return b'FWS'+raw[3:8]+zlib.decompress(raw[8:])
    return raw

def parse_tags(d, start):
    p=start; out=[]
    while p+2<=len(d):
        rh=struct.unpack_from('<H',d,p)[0]; p+=2
        code=rh>>6; ln=rh&0x3F
        if ln==0x3F: ln=struct.unpack_from('<I',d,p)[0]; p+=4
        out.append((code,d[p:p+ln])); p+=ln
        if code==0: break
    return out

def po2(payload):
    r=R(payload)
    f=r.u8()
    has = dict(move=f&1, char=(f>>1)&1, matrix=(f>>2)&1, cxform=(f>>3)&1,
               ratio=(f>>4)&1, name=(f>>5)&1, clip=(f>>6)&1, actions=(f>>7)&1)
    depth=r.u16()
    cid = r.u16() if has['char'] else None
    m = r.matrix() if has['matrix'] else None
    o = dict(depth=depth, characterId=cid, isMove=bool(has['move']))
    if m: o.update(m)
    if has['cxform']:
        # skip colour transform with alpha
        r.align(); hasA=r.ub(1); hasM=r.ub(1); n=r.ub(4)
        if hasM: [r.sb(n) for _ in range(4)]
        if hasA: [r.sb(n) for _ in range(4)]
        r.align()
    if has['ratio']: o['ratio']=r.u16()
    if has['name']: o['name']=r.cstr()
    return o

def analyse(path, doll_id):
    raw=open(path,'rb').read()
    d=body(raw)
    r=R(d); r.i=8
    stage=r.rect()
    frate=r.fixed8(); fcount=r.u16()
    tags=parse_tags(d, r.i)
    counts={}
    places=[]; sprites=[]; shapes=0; frames=0
    for code,pl in tags:
        nm=TAGN.get(code,f"Tag{code}")
        counts[nm]=counts.get(nm,0)+1
        if code==26:
            try: places.append(po2(pl))
            except Exception: pass
        elif code==39:
            sid=struct.unpack_from('<H',pl,0)[0]
            fc=struct.unpack_from('<H',pl,2)[0]
            sub=parse_tags(pl,4)
            kids=[]
            for c2,p2 in sub:
                if c2==26:
                    try: kids.append(po2(p2))
                    except Exception: pass
            sprites.append(dict(spriteId=sid, frameCount=fc, tagCount=len(sub),
                                placements=len(kids),
                                childIds=sorted({k['characterId'] for k in kids if k.get('characterId')}),
                                childNames=sorted({k['name'] for k in kids if k.get('name')})))
        elif code in (2,22,32,83): shapes+=1
        elif code==1: frames+=1
    return dict(
        dollId=doll_id, file=path.split('/')[-1], bytesCompressed=len(raw), bytesRaw=len(d),
        swfVersion=d[3], compression=raw[:3].decode(),
        stageTwips=dict(xMin=stage[0],xMax=stage[1],yMin=stage[2],yMax=stage[3]),
        stagePx=dict(width=round((stage[1]-stage[0])/20.0,2), height=round((stage[3]-stage[2])/20.0,2)),
        frameRate=frate, frameCount=fcount, rootFrames=frames,
        shapeCount=shapes, spriteCount=len(sprites),
        rootPlacementCount=len(places),
        tagCounts=counts,
        rootPlacements=places,
        sprites=sprites)

if __name__=="__main__":
    res = analyse(sys.argv[2], sys.argv[1])
    txt = json.dumps(res, ensure_ascii=False, indent=1)
    if len(sys.argv) > 3:
        open(sys.argv[3], "w", encoding="utf-8", newline="").write(txt)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(txt)

import re, sys
from pathlib import Path

# --- Parse dump ---
src = Path.home()/"workspace/user/files/pc-int.dmp"
mem = {}
checks = []
for line in src.read_text().splitlines():
    line=line.strip()
    if not line: continue
    m = re.match(r'^([0-9A-Fa-f]{4}):((?:[0-9A-Fa-f]{2} )+|[0-9A-Fa-f]{2}(?: [0-9A-Fa-f]{2})*):([0-9A-Fa-f]{2})$', line)
    if not m:
        print("UNPARSED:", line); continue
    addr=int(m.group(1),16)
    data=[int(x,16) for x in m.group(2).split()]
    cks=int(m.group(3),16)
    for i,b in enumerate(data): mem[addr+i]=b
    # test checksum candidates
    s = sum(data)&0xFF
    s2 = (sum(data)+ (addr>>8) + (addr&0xFF))&0xFF
    checks.append((addr, cks, s, s2))
bad_s = [c for c in checks if c[1]!=c[2]]
bad_s2 = [c for c in checks if c[1]!=c[3]]
print(f"lines={len(checks)} range={min(mem):04X}-{max(mem):04X} bytes={len(mem)}")
print(f"checksum==sum(bytes): bad={len(bad_s)} ; checksum==sum(addr+bytes): bad={len(bad_s2)}")
if bad_s[:3]: print("sum-bytes mismatches:", bad_s[:3])
if bad_s2[:3]: print("sum-addr mismatches:", bad_s2[:3])

start=min(mem); end=max(mem)
raw=bytes(mem[a] for a in range(start,end+1))
(Path(__file__).parent/"pc-int.bin").write_bytes(raw)

# --- Instruction set ported from pokecom-go-plus Sc61860InstructionSet.kt ---
NONE,IMM,ADDR,RELP,RELM,PAGE,EMB,CASE1 = range(8)
LEN={NONE:1,EMB:1,IMM:2,RELP:2,RELM:2,PAGE:2,ADDR:3,CASE1:4}
defs={}  # opcode -> [mnemonic, operand, flow, encodable]
def define(op,mn,operand=NONE,flow='NEXT',enc=True):
    defs[op]=[mn,operand,flow,enc]
def row(start,mns):
    for i,mn in enumerate(mns.split()):
        if mn!='-': define(start+i,mn)
row(0x00,"LII LIJ LIA LIB IX DX IY DY MVW EXW MVB EXB ADN SBN ADW SBW")
row(0x10,"LIDP LIDL LIP LIQ ADB SBB - - MVWD EXWD MVBD EXBD SRW SLW FILM FILD")
row(0x20,"LDP LDQ LDR CLRA IXL DXL IYS DYS JRNZP JRNZM JRNCP JRNCM JRP JRM - LOOP")
row(0x30,"STP STQ STR NOPT PUSH MVWP - RTN JRZP JRZM JRCP JRCM - - - -")
row(0x40,"INCI DECI INCA DECA ADM SBM ANMA ORMA INCK DECK INCM DECM INA NOPW WAIT CUP")
row(0x50,"INCP DECP STD MVDM MVMP MVMD LDPC LDD SWP LDM SL POP - OUTA - OUTF")
row(0x60,"ANIM ORIM TSIM CPIM ANIA ORIA TSIA CPIA NOPT CASE2 NOPT TEST - - - CDN")
row(0x70,"ADIM SBIM - - ADIA SBIA - - CALL JP CASE1 - JPNZ JPNC JPZ JPC")
row(0xC0,"INCJ DECJ INCB DECB ADCM SBCM TSMA CPMA INCL DECL INCN DECN INB NOPW NOPT -")
row(0xD0,"SC RC SR NOPW ANID ORID TSID - LEAVE NOPW EXAB EXAM - OUTB - OUTC")
for op in range(0x80,0xC0): define(op,"LP",EMB)
for op in range(0xE0,0x100): define(op,"CAL",PAGE,'CALL')
def setop(rng,operand):
    for op in rng: defs[op][1]=operand
setop(range(0x00,0x04),IMM); setop(range(0x11,0x14),IMM); setop([0x4E],IMM)
setop(range(0x60,0x68),IMM); setop([0x6B],IMM); setop([0x70,0x71],IMM); setop([0x74,0x75],IMM); setop([0xD4,0xD5,0xD6],IMM)
setop([0x10],ADDR); setop([0x78,0x79],ADDR); setop(range(0x7C,0x80),ADDR)
for op in [0x28,0x2A,0x2C,0x38,0x3A]: defs[op][1]=RELP
for op in [0x29,0x2B,0x2D,0x2F,0x39,0x3B]: defs[op][1]=RELM
defs[0x7A][1]=CASE1; defs[0x7A][2]='NEXT'
for op in [0x28,0x29,0x2A,0x2B,0x38,0x39,0x3A,0x3B]: defs[op][2]='COND'
for op in [0x2C,0x2D,0x79]: defs[op][2]='JUMP'
defs[0x78][2]='CALL'; defs[0x37][2]='RETURN'; defs[0x69][2]='TABLE'
for op in range(0x7C,0x80): defs[op][2]='COND'
for op in [0x72,0x73,0x76,0x77,0xD7]: defs[op]=["UNDOC",IMM,'NEXT',False]

def hx(v,w): return f"{v:0{w}X}"

def decode(addr):
    op=mem[addr]
    d=defs.get(op)
    length=LEN[d[1]] if d else 1
    bs=[mem[addr+i] for i in range(length)]
    operand=None; target=None
    if d:
        enc=d[1]
        if enc in (IMM,RELP,RELM,PAGE): operand=bs[1]
        elif enc==EMB: operand=op&0x3F
        elif enc==ADDR: operand=(bs[1]<<8)|bs[2]; target=operand
        elif enc==CASE1: operand=(bs[1]<<16)|(bs[2]<<8)|bs[3]
        if enc==RELP: target=((addr+1)+operand)&0xFFFF
        elif enc==RELM: target=((addr+1)-operand)&0xFFFF
        elif enc==PAGE: target=((op&0x1F)<<8)|operand
    return d,bs,operand,target

def fmt(addr):
    d,bs,operand,target=decode(addr)
    if d is None: return f"DB 0x{bs[0]:02X}",d,bs,target
    enc=d[1]
    if enc==NONE: txt=d[0]
    elif enc==IMM: txt=f"{d[0]} 0x{operand:02X}"
    elif d[0]=="LOOP": txt=f"LOOP 0x{operand:02X}"
    elif enc in (ADDR,RELP,RELM,PAGE): txt=f"{d[0]} 0x{target:04X}"
    elif enc==CASE1: txt=f"{d[0]} 0x{operand:06X}"
    elif enc==EMB: txt=f"{d[0]} 0x{operand:02X}"
    return txt,d,bs,target

# canonical encodable opcode per mnemonic (first defined, in opcode order)
canon={}
for op in sorted(defs):
    if defs[op][3] and defs[op][0] not in canon: canon[defs[op][0]]=op

lines=[]; addr=start; targets={}
while addr<=end:
    d=defs.get(mem[addr])
    length=LEN[d[1]] if d else 1
    if length> end-addr+1:
        for i in range(end-addr+1):
            lines.append((addr+i,f"DB 0x{mem[addr+i]:02X}",[mem[addr+i]],None))
        break
    txt,d,bs,target=fmt(addr)
    source=txt
    if d is not None:
        c=canon.get(d[0])
        if c is None or (c!=mem[addr] and d[1] not in (EMB,PAGE)):
            source="DB "+", ".join(f"0x{b:02X}" for b in bs)
    lines.append((addr,source,bs,target))
    if target is not None and d and d[2] in ('COND','JUMP','CALL','TABLE'): targets.setdefault(target,[]).append(addr)
    addr+=length

def marker(a, bs):
    d=defs.get(bs[0])
    if d is None: return ""
    if d[0]=="LOOP": return " ; <REL 戻りバイト数>"
    if d[1] in (RELP,RELM): return " ; <REL 相対>"
    if d[1]==ADDR: return " ; <ABS 絶対アドレス>"
    if d[1]==PAGE: return " ; <ROM ページ内コール>"
    return ""

legend="; マーカー: <ABS>=絶対アドレス即値 (移植時に要変更), <REL>=相対 (即値はアドレスではない), <ROM>=ROM内アドレス"
addrset={a for a,_,_,_ in lines}
# label every in-range branch/call target plus the expansion entry C5D0.
# CAL (ROM) targets stay numeric.
label_targets={t for t in targets if start<=t<=end} | {0xC5D0}
equ_targets=sorted(t for t in label_targets if t not in addrset)
def lab(t): return f"L{t:04X}"
def with_labels(source, t):
    if t is not None and t in label_targets:
        return re.sub(r'0x[0-9A-F]{4}', lab(t), source, count=1)
    return source
equ_lines=[f"{lab(t)} EQU 0x{t:04X}  ; オーバーラップ入口または範囲外のため EQU で定義" for t in equ_targets]

out=[f"ORG 0x{start:04X}", legend]+equ_lines+[""]
for a,source,bs,t in lines:
    if a in label_targets: out.append(f"{lab(a)}:")
    out.append(f"    {with_labels(source,t):<20} ; {a:04X}: "+" ".join(f"{b:02X}" for b in bs)+marker(a,bs))
(Path(__file__).parent/"pc-int.asm").write_text("\n".join(out)+"\n")

# Labeled listing for reading (same labeled content)
out2=[f"; PC-1245 PC Interpreter - labeled listing", f"; range 0x{start:04X}-0x{end:04X} ({len(raw)} bytes)", legend]+equ_lines+[""]
for a,source,bs,t in lines:
    if a in label_targets: out2.append(f"{lab(a)}:")
    out2.append(f"    {with_labels(source,t):<20} ; {a:04X}: "+" ".join(f"{b:02X}" for b in bs)+marker(a,bs))
(Path(__file__).parent/"pc-int-labeled.lst").write_text("\n".join(out2)+"\n")

print(f"instructions={len(lines)} labeled targets={len(label_targets)} equ={len(equ_targets)}")

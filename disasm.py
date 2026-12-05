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
for op in [0x2C,0x2D,0x79,0x2F]: defs[op][2]='JUMP'  # LOOP also branches (to a label)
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
    if d[0]=="LOOP": return " ; <REL 相対 (戻りバイト数はアセンブラが計算)>"
    if d[1] in (RELP,RELM): return " ; <REL 相対>"
    if d[1]==ADDR: return " ; <ABS 絶対アドレス>"
    if d[1]==PAGE: return " ; <ROM ページ内コール>"
    return ""


# ---- machine-dependent symbols (defined by EQU in the header) ----
ROM_NAMES = {
 0x118F: "ROM_GET_TOP",   # X <- (C6E1) program top
 0x11AF: "ROM_PRINT",     # PRINT display (BASIC ROM 44FB)
 0x11C7: "ROM_PUSH_X",    # push X
 0x11D2: "ROM_POP_X",     # pop X
 0x11E0: "ROM_PORTC_INIT",# port C init
 0x11EE: "ROM_SETY_BA",   # Y <- BA
 0x11F5: "ROM_SETY_BA1",  # Y <- BA-1
 0x11F9: "ROM_SETY_TXT",  # Y <- text buffer - 1
 0x1899: "ROM_NEXT_RET",  # X <- (1C,1D) NEXT return
 0x1D0D: "ROM_KEY_WAIT",  # key wait (STOP)
 0x1F44: "ROM_INKEY",     # INKEY$ key scan
 0x1FB1: "ROM_PORTC_OUT", # port C output (BEEP)
}
ROM_COMMENTS = {
 0x118F: "プログラム先頭取得 X←(C6E1)", 0x11AF: "PRINT表示 (BASIC ROM 44FB)",
 0x11C7: "X退避", 0x11D2: "X復帰", 0x11E0: "ポートC初期化",
 0x11EE: "Y←BA (DEG/SQR用)", 0x11F5: "Y←BA-1 (DEG/SQR用)",
 0x11F9: "Y←テキストバッファ-1", 0x1899: "X←(1C,1D) NEXTの戻り",
 0x1D0D: "キー待ち (STOP)", 0x1F44: "INKEY$キースキャン", 0x1FB1: "ポートC出力 (BEEP)",
}
DATA_NAMES = {
 0x0000: "BEEP_BUF",    # BEEP pattern write base (details unconfirmed)
 0xC600: "VAR_AREA",    # variable area top (array variables)
 0xC686: "FIXED_VAR",   # fixed variable A (A=C686..Z=C69F)
 0xC688: "FIXED_VAR_C", # initial operand of patched LIDP (= variable C)
 0xC6B1: "PTR_SAVE",    # execution pointer save area
 0xC6DA: "RAM_C6DA",    # zeroed at init (purpose unconfirmed)
 0xC7B0: "TEXT_BUF",    # display text buffer
 0xF800: "DISP_TOP",    # display RAM top (COS)
 0xF83B: "DISP_PEEK",   # display RAM base for PEEK
}
DATA_COMMENTS = {
 0x0000: "BEEPのパターン書き込み先（詳細は要確認）", 0xC600: "変数領域先頭（配列変数）",
 0xC686: "固定変数 A のアドレス", 0xC688: "パッチされる LIDP の初期値（固定変数 C）",
 0xC6B1: "実行ポインタ退避先", 0xC6DA: "初期設定で 0 を書く領域（用途は要確認）",
 0xC7B0: "表示テキストバッファ", 0xF800: "表示 RAM 先頭", 0xF83B: "PEEK 用の表示 RAM 基準",
}
PATCH_POINTS = {0xC391, 0xC3A6, 0xC4BA, 0xC575}  # LIDP operands patched at runtime (self-modifying)

legend="; マーカー: <ABS>=絶対アドレス即値 (移植時に要変更), <REL>=相対 (即値はアドレスではない), <ROM>=ROM内アドレス"
addrset={a for a,_,_,_ in lines}
# label every in-range branch/call target plus the expansion entry C5D0.
# CAL (ROM) targets stay numeric.
label_targets={t for t in targets if start<=t<=end} | {0xC5D0} | PATCH_POINTS
equ_targets=sorted(t for t in label_targets if t not in addrset)
def lab(t): return f"L{t:04X}"
def with_labels(source, t):
    if source.startswith("CAL") and t in ROM_NAMES:
        return re.sub(r'0x[0-9A-F]{4}', ROM_NAMES[t], source, count=1)
    if source.startswith("LIDP"):
        m = re.search(r'0x([0-9A-F]{4})', source)
        if m:
            v = int(m.group(1), 16)
            if v in DATA_NAMES: return source.replace(m.group(0), DATA_NAMES[v], 1)
            if v in PATCH_POINTS: return source.replace(m.group(0), lab(v), 1)
        return source
    if t is not None and t in label_targets:
        return re.sub(r'0x[0-9A-F]{4}', lab(t), source, count=1)
    return source
# labels that fall inside an instruction are placed in the code body by
# splitting the host instruction into DB chunks; only LC5D0 (outside the
# program body) stays an EQU.
mid_labels = {t for t in equ_targets if t != 0xC5D0}
equ_lines = ["; --- ROM ルーチン (機種依存) ---"] \
  + [f"{ROM_NAMES[a]} EQU 0x{a:04X}  ; {ROM_COMMENTS[a]}" for a in sorted(ROM_NAMES)] \
  + ["; --- データアドレス (機種依存) ---"] \
  + [f"{DATA_NAMES[a]} EQU 0x{a:04X}  ; {DATA_COMMENTS[a]}" for a in sorted(DATA_NAMES)] \
  + ["; --- 範囲外ラベル ---", "LC5D0 EQU 0xC5D0  ; 拡張ルーチン入口 (本体の範囲外)"]

def emit(a, source, bs, t):
    """Return listing lines for one instruction, splitting into DB chunks
    when a label falls inside it."""
    interior = [a+i for i in range(1, len(bs)) if a+i in mid_labels]
    if not interior:
        lines_out = []
        if a in label_targets: lines_out.append(f"{lab(a)}:")
        lines_out.append(f"    {with_labels(source,t):<20} ; {a:04X}: "+" ".join(f"{b:02X}" for b in bs)+marker(a,bs))
        return lines_out
    lines_out = []
    if a in label_targets: lines_out.append(f"{lab(a)}:")
    bounds = [a]+interior+[a+len(bs)]
    for k in range(len(bounds)-1):
        s, e = bounds[k], bounds[k+1]
        chunk = bs[s-a:e-a]
        if k > 0: lines_out.append(f"{lab(s)}:")
        note = f"  ; {with_labels(source,t)} を分割 (途中にラベル)" if k == 0 else ""
        lines_out.append(f"    {'DB '+', '.join(f'0x{b:02X}' for b in chunk):<20} ; {s:04X}: "+" ".join(f"{b:02X}" for b in chunk)+note)
    return lines_out

out=[f"ORG 0x{start:04X}", legend]+equ_lines+[""]
for a,source,bs,t in lines:
    out.extend(emit(a,source,bs,t))
(Path(__file__).parent/"pc-int.asm").write_text("\n".join(out)+"\n")

# Labeled listing for reading (same labeled content)
out2=[f"; PC-1245 PC Interpreter - labeled listing", f"; range 0x{start:04X}-0x{end:04X} ({len(raw)} bytes)", legend]+equ_lines+[""]
for a,source,bs,t in lines:
    out2.extend(emit(a,source,bs,t))
(Path(__file__).parent/"pc-int-labeled.lst").write_text("\n".join(out2)+"\n")

print(f"instructions={len(lines)} labeled targets={len(label_targets)} equ={len(equ_targets)}")

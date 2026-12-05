import re
from pathlib import Path

base = Path(__file__).parent
lines = (base/"pc-int-labeled.lst").read_text().splitlines()

# parse labeled listing
insns = []  # (addr, label, text, bytes)
pending_label = None
for ln in lines:
    m = re.match(r'^(L[0-9A-F]{4}):$', ln)
    if m: pending_label = m.group(1); continue
    m = re.match(r'^\s+(.*?)\s*; ([0-9A-F]{4}): ([0-9A-F ]+?)(?:\s*; (<[^>]+>.*))?$', ln)
    if m:
        insns.append((int(m.group(2),16), pending_label, m.group(1).strip(), m.group(3).strip(), m.group(4) or ""))
        pending_label = None

BLOCKS = {
0xC200: ("PRINT 文ハンドラ", "文字列リテラルをテキストバッファへ集め、ROM の表示ルーチンで表示する。"),
0xC21F: ("CALL 文ハンドラ", "次の PRINT の表示位置（カーソル）を指定する。"),
0xC227: ("RND 関数処理", "乱数を作る。式評価からも呼ばれる。"),
0xC252: ("SQR 文ハンドラ", "画面を白黒反転する。ポインタ設定は ROM 11F5/11EE。"),
0xC26E: ("IF 文ハンドラ", "条件判定。内部RAM 0x19 に比較用数値を保存する。"),
0xC2B7: ("PRINT サブルーチン", "CAL 11AF（BASIC ROM 44FB）で表示する共通処理。"),
0xC2CA: ("初期設定", "&C6DA へ 0 を書く。C2D0 と対の入口。"),
0xC2D0: ("表示クリア・サブ入口", "LIA 0x21 を種に C2D6 の初期化へ合流する。"),
0xC2D4: ("初期化サブ（共通）", "&C7B0 へ LII 0x20 回 FILD でフィルする。C2CA/C2DD から呼ばれる。"),
0xC2DD: ("Ret 処理サブ", "初期化サブを呼び、'X' (0x58) を STR で書いて戻る。"),
0xC2E4: ("エラー位置の調整・実行ポインタ退避", "実行ポインタ（内部RAM 04/05）を &C6B1 へ退避し、内部RAM 0x15 の値でポインタを前後に調整して戻る。エラー表示のカーソル位置合わせとみられる。"),
0xC2FE: ("メイン・ルーチン", "表1 では C300。実際は C2FE の MVW から始まる。ポート C 初期化（CAL 11E0）と初期設定を経て実行ループへ。"),
0xC307: ("実行開始・先頭走査", "CAL 118F で X にプログラム先頭を取り込む前段。0xFF（終端）判定からディスパッチへ。"),
0xC30E: ("コマンド判断（ディスパッチ）", "X の指すコードを IXL で取り、CPIA の列で各文ハンドラへ振り分ける。コードは BASIC のトークン。"),
0xC367: ("COM$ 処理（推測）", "X を退避 (CAL 11C7) して拡張ルーチン &C5D0 を呼び、X を復帰 (CAL 11D2) する。トークン 0x89 の行き先。"),
0xC370: ("その他のコードの振り分け", "ディスパッチで一致しなかったコードを C378 の判定へ送る。"),
0xC372: ("式評価ラッパ", "C500（式評価）を呼び、結果（内部RAM 0x10）を A に取り出して戻る。8 か所から呼ばれる。"),
0xC378: ("変数名チェック", "コードが 0x51〜0x6A（変数 A〜Z のコード範囲）か判定する。範囲外はエラー合流 C4F1 へ。"),
0xC382: ("変数代入処理", "変数コードからアドレスを求め（固定変数は &C686〜）、式評価の結果を格納する。"),
0xC390: ("オーバーラップ入口", "C38F の LIDP の2バイト目 0xC6 = TSMA から実行する入口。"),
0xC3A9: ("メインループ戻り口", "各ハンドラからここへ戻り、次のコードの判定（0x1D で継続判定）を経てディスパッチへ。"),
0xC3B8: ("四則演算処理", "オーバーラップ入口（C3B7 の LII の2バイト目 0x67 = CPIA）。演算子コードで +, -, * の処理へ分岐する。"),
0xC400: ("WAIT 文ハンドラ", "時間待ちループ。"),
0xC418: ("COS 文ハンドラ", "画面クリア（CLS 相当）。"),
0xC425: ("CLEAR 文ハンドラ", "LIDP &C600 を FILD し、変数領域をクリアする。"),
0xC42F: ("BEEP 文ハンドラ", "CAL 1FB1（ポート C 出力）で音を出す。"),
0xC44E: ("STOP 文ハンドラ", "CAL 1D0D でキーを待ち、一時停止する。"),
0xC457: ("DEG 文ハンドラ", "グラフィック・パターンを表示する。"),
0xC47B: ("GOTO 文ハンドラ", "CAL 118F で先頭から行番号を探索する。"),
0xC4A0: ("除算エラー処理（表1）", "式評価を呼び、結果で分岐して PEEK 処理へ合流する。"),
0xC4A8: ("PEEK 関数処理", "指定アドレスの内容を読む。"),
0xC4BD: ("\" 処理", "引用符（コメント開始）の処理。行末まで読み飛ばす。"),
0xC4C9: ("NEXT 文ハンドラ", "CAL 1899 で FOR の戻り先を X へ戻す。"),
0xC4D8: ("FOR 文ハンドラ", "繰り返し回数を内部RAM 0x1C/0x1D 周辺へ保存する。"),
0xC4F1: ("エラー合流（文法エラー）", "オーバーラップ入口。エラーコード 1 を内部RAM 0x14 へ入れ、エラー終了処理 C584 へ。"),
0xC4F3: ("エラー合流（演算エラー）", "オーバーラップ入口。LIA 0x02 と対で、エラーコード 2 を入れて C584 へ。"),
0xC500: ("式評価サブルーチン・コール", "式評価の入口。項を取り、AND (0x81) / OR (0x85) をループ処理し、C3B8（四則演算）へ渡す。"),
0xC520: ("式評価 (1)", "オーバーラップ入口（C51F の LII の2バイト目 0x24 = IXL）。次の項を取り出す中心処理。"),
0xC52F: ("式評価 (2)", "INKEY$ (CAL 1F44) など関数を含む項の評価。"),
0xC550: ("式評価への合流（オーバーラップ入口）", "C54F の LII の2バイト目 0x04 = IX から実行する入口。定数処理 C5A0 から戻る。"),
0xC560: ("変数処理", "変数コードから値を取り出す。"),
0xC580: ("終了処理入口（オーバーラップ）", "C57F の LII の2バイト目 0x79 = JP。Ret 処理サブ C2DD へ飛ぶ。END や終端 0xFF の行き先。"),
0xC584: ("エラー終了処理 (1)", "C2E4 で位置調整し 'X' (0x58) を STR で書き、スタックを調整して戻る。"),
0xC58F: ("エラー終了処理 (2)", "C584 と同型で、内部RAM 0x15 へ '0' (0x30) も書く。"),
0xC59A: ("作業フラグクリア", "内部RAM 0x1E をクリアして初期設定 C2CA へ。メイン・ルーチンから呼ばれる。"),
0xC5A0: ("定数処理", "16進文字 (0x40〜0x57 の範囲判定) を数値化する。'0'〜'9' は -0x40、'A'〜'F' はさらに -0x07。"),
0xC5CD: ("変数処理への合流", "定数処理から JP で C560 へ合流する入口。"),
}
ROM = {
0x118F: "ROM: X ← (C6E1) プログラム先頭取得",
0x11AF: "ROM: PRINT 表示 (BASIC ROM 44FB)",
0x11C7: "ROM: X を退避",
0x11D2: "ROM: X を復帰",
0x11E0: "ROM: ポート C 初期化",
0x11EE: "ROM: Y ← BA (DEG/SQR 用)",
0x11F5: "ROM: Y ← BA-1 (DEG/SQR 用)",
0x11F9: "ROM: Y ← テキストバッファ-1",
0x1899: "ROM: X ← (1C,1D) NEXT の戻り",
0x1D0D: "ROM: キー待ち (STOP)",
0x1F44: "ROM: INKEY$ キースキャン",
0x1FB1: "ROM: ポート C 出力 (BEEP)",
}
NAMES = {a: v[0] for a, v in BLOCKS.items()}

out = []
out.append("; ================================================================")
out.append("; PC-1245 PCインタープリタ  コメント付きディスアセンブル")
out.append("; 本体: 0xC200-0xC5CF (976 bytes)  SC61860")
out.append("; 根拠: PiO 掲載記事の表1 (アドレス・マップ)、ユーザ提供の表2.4")
out.append(";       (ROM ルーチン)、ANALYSIS.md の構造解析")
out.append("; 推測を含むコメントには (推測) と付けた")
out.append("; マーカー: <ABS>=絶対アドレス即値 (移植時に要変更), <REL>=相対 (即値はアドレスではない), <ROM>=ROM内アドレス")
out.append("; ================================================================")
out.append("ORG 0xC200")
for ln in lines:
    if " EQU " in ln: out.append(ln)
out.append("")

# dispatch CPIA annotations: CPIA followed within 2 insns by conditional jump to a named block
cpia_note = {}
for i, (addr, label, text, b, mk) in enumerate(insns):
    m = re.match(r'CPIA 0x([0-9A-F]{2})', text)
    if m and 0xC300 <= addr <= 0xC370:
        for j in range(i+1, min(i+3, len(insns))):
            t2 = insns[j][2]
            m2 = re.match(r'(?:JRZP|JRNZP|JRCP|JRNCP|JRZM|JRNZM|JPZ|JPC|JPNC|JPNZ|JRP|JP) (?:0x|L)([0-9A-F]{4})', t2)
            if m2:
                tgt = int(m2.group(1), 16)
                if tgt in NAMES:
                    cpia_note[addr] = f"トークン 0x{m.group(1)} → {NAMES[tgt]}"
                break

for addr, label, text, b, mk in insns:
    if addr in BLOCKS:
        title, note = BLOCKS[addr]
        out.append("")
        out.append("; ------------------------------------------------------------")
        out.append(f"; [{addr:04X}] {title}")
        out.append(f"; {note}")
        out.append("; ------------------------------------------------------------")
    if label: out.append(f"{label}:")
    comment = ""
    ROM_BY_NAME = {v.split(":")[0].replace("ROM","ROM",1): None for v in []}
    NAME2PURPOSE = {
      "ROM_GET_TOP": "ROM: X ← (C6E1) プログラム先頭取得", "ROM_PRINT": "ROM: PRINT 表示 (BASIC ROM 44FB)",
      "ROM_PUSH_X": "ROM: X を退避", "ROM_POP_X": "ROM: X を復帰", "ROM_PORTC_INIT": "ROM: ポート C 初期化",
      "ROM_SETY_BA": "ROM: Y ← BA (DEG/SQR 用)", "ROM_SETY_BA1": "ROM: Y ← BA-1 (DEG/SQR 用)",
      "ROM_SETY_TXT": "ROM: Y ← テキストバッファ-1", "ROM_NEXT_RET": "ROM: X ← (1C,1D) NEXT の戻り",
      "ROM_KEY_WAIT": "ROM: キー待ち (STOP)", "ROM_INKEY": "ROM: INKEY$ キースキャン",
      "ROM_PORTC_OUT": "ROM: ポート C 出力 (BEEP)",
    }
    m = re.match(r'CAL (ROM_[A-Z0-9_]+)', text)
    if m and m.group(1) in NAME2PURPOSE: comment = NAME2PURPOSE[m.group(1)]
    LIDP_NOTE = {
      "VAR_AREA": "変数領域先頭", "FIXED_VAR": "固定変数 A", "FIXED_VAR_C": "パッチ対象 LIDP の初期値",
      "PTR_SAVE": "実行ポインタ退避先", "TEXT_BUF": "表示テキストバッファ", "DISP_TOP": "表示 RAM 先頭",
      "DISP_PEEK": "PEEK 用の表示 RAM 基準", "BEEP_BUF": "BEEP パターン書き込み先", "RAM_C6DA": "初期設定で 0 を書く領域",
      "LC391": "自己書き換え位置（後続 LIDP のオペランド下位バイト）",
      "LC3A6": "自己書き換え位置（後続 LIDP のオペランド下位バイト）",
      "LC4BA": "自己書き換え位置（後続 LIDP のオペランド下位バイト）",
      "LC575": "自己書き換え位置（後続 LIDP のオペランド下位バイト）",
    }
    m = re.match(r'LIDP ([A-Z][A-Z0-9_]+)', text)
    if m and m.group(1) in LIDP_NOTE and not comment: comment = LIDP_NOTE[m.group(1)]
    m = re.match(r'(CALL|JP|JPZ|JPC|JPNC|JPNZ) (?:0x|L)([0-9A-F]{4})', text)
    if m and int(m.group(2),16) in NAMES and int(m.group(2),16) != addr:
        comment = NAMES[int(m.group(2),16)]
    OVERRIDES = {
        0xC314: "終端コード 0xFF の判定（C30A 側の終了判定へ）",
        0xC318: "トークン 0xD2 → 読み飛ばしてディスパッチ先頭へ",
        0xC333: "トークン 0xD4 → C30A 経由で継続判定へ",
        0xC363: "トークン 0x89 → 一致すればフォールスルーの COM$ 処理（推測）へ、不一致は C370 へ",
    }
    if addr in OVERRIDES: comment = OVERRIDES[addr]
    elif addr in cpia_note: comment = cpia_note[addr]
    line = f"    {text:<20} ; {addr:04X}: {b}"
    if mk: line += f" ; {mk}"
    if comment: line += f"  ; {comment}"
    out.append(line)

(base/"pc-int-commented.asm").write_text("\n".join(out)+"\n")
print(f"instructions: {len(insns)}, blocks: {len(BLOCKS)}, dispatch notes: {len(cpia_note)}")

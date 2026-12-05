ORG 0xC200
; マーカー: <ABS>=絶対アドレス即値 (移植時に要変更), <REL>=相対 (即値はアドレスではない), <ROM>=ROM内アドレス
; --- ROM ルーチン (機種依存) ---
ROM_GET_TOP EQU 0x118F  ; プログラム先頭取得 X←(C6E1)
ROM_PRINT EQU 0x11AF  ; PRINT表示 (BASIC ROM 44FB)
ROM_PUSH_X EQU 0x11C7  ; X退避
ROM_POP_X EQU 0x11D2  ; X復帰
ROM_PORTC_INIT EQU 0x11E0  ; ポートC初期化
ROM_SETY_BA EQU 0x11EE  ; Y←BA (DEG/SQR用)
ROM_SETY_BA1 EQU 0x11F5  ; Y←BA-1 (DEG/SQR用)
ROM_SETY_TXT EQU 0x11F9  ; Y←テキストバッファ-1
ROM_NEXT_RET EQU 0x1899  ; X←(1C,1D) NEXTの戻り
ROM_KEY_WAIT EQU 0x1D0D  ; キー待ち (STOP)
ROM_INKEY EQU 0x1F44  ; INKEY$キースキャン
ROM_PORTC_OUT EQU 0x1FB1  ; ポートC出力 (BEEP)
; --- データアドレス (機種依存) ---
BEEP_BUF EQU 0x0000  ; BEEPのパターン書き込み先（詳細は要確認）
VAR_AREA EQU 0xC600  ; 変数領域先頭（配列変数）
FIXED_VAR EQU 0xC686  ; 固定変数 A のアドレス
FIXED_VAR_C EQU 0xC688  ; パッチされる LIDP の初期値（固定変数 C）
PTR_SAVE EQU 0xC6B1  ; 実行ポインタ退避先
RAM_C6DA EQU 0xC6DA  ; 初期設定で 0 を書く領域（用途は要確認）
TEXT_BUF EQU 0xC7B0  ; 表示テキストバッファ
DISP_TOP EQU 0xF800  ; 表示 RAM 先頭
DISP_PEEK EQU 0xF83B  ; PEEK 用の表示 RAM 基準
; --- 範囲外ラベル ---
LC5D0 EQU 0xC5D0  ; 拡張ルーチン入口 (本体の範囲外)

LC200:
    IX                   ; C200: 04
    CAL ROM_SETY_TXT     ; C201: F1 F9 ; <ROM ページ内コール>
    LP 0x20              ; C203: A0
    LDM                  ; C204: 59
    PUSH                 ; C205: 34
LC206:
    IY                   ; C206: 06
    LOOP LC206           ; C207: 2F 02 ; <REL 相対 (戻りバイト数はアセンブラが計算)>
    DY                   ; C209: 07
LC20A:
    IXL                  ; C20A: 24
    CPIA 0x12            ; C20B: 67 12
    JRZP LC216           ; C20D: 38 08 ; <REL 相対>
    DECA                 ; C20F: 43
    JRCP LC2B7           ; C210: 3A A6 ; <REL 相対>
    INCA                 ; C212: 42
    IYS                  ; C213: 26
    JRM LC20A            ; C214: 2D 0B ; <REL 相対>
LC216:
    CAL ROM_PUSH_X       ; C216: F1 C7 ; <ROM ページ内コール>
    CAL ROM_PRINT        ; C218: F1 AF ; <ROM ページ内コール>
    CAL ROM_POP_X        ; C21A: F1 D2 ; <ROM ページ内コール>
LC21C:
    JP LC3AA             ; C21C: 79 C3 AA ; <ABS 絶対アドレス>
LC21F:
    CALL LC372           ; C21F: 78 C3 72 ; <ABS 絶対アドレス>
    LP 0x20              ; C222: A0
    EXAM                 ; C223: DB
    JP LC3A9             ; C224: 79 C3 A9 ; <ABS 絶対アドレス>
LC227:
    CALL LC520           ; C227: 78 C5 20 ; <ABS 絶対アドレス>
    LP 0x00              ; C22A: 80
    EXAM                 ; C22B: DB
    DECI                 ; C22C: 41
    LDM                  ; C22D: 59
    LIB 0xFF             ; C22E: 03 FF
    SC                   ; C230: D0
LC231:
    EXAB                 ; C231: DA
    SR                   ; C232: D2
    EXAB                 ; C233: DA
    SL                   ; C234: 5A
    JRNCM LC231          ; C235: 2B 05 ; <REL 相対>
LC237:
    LP 0x3D              ; C237: BD
    LDM                  ; C238: 59
    SWP                  ; C239: 58
    TEST 0x02            ; C23A: 6B 02
LC23C:
    INCA                 ; C23C: 42
    TEST 0x02            ; C23D: 6B 02
    JRZM LC23C           ; C23F: 39 04 ; <REL 相対>
    ADM                  ; C241: 44
    LP 0x3C              ; C242: BC
    ADIM 0x71            ; C243: 70 71
    LDM                  ; C245: 59
    LP 0x3D              ; C246: BD
    ADM                  ; C247: 44
    LDM                  ; C248: 59
    EXAB                 ; C249: DA
    LP 0x03              ; C24A: 83
    ANMA                 ; C24B: 46
    EXAB                 ; C24C: DA
    LP 0x00              ; C24D: 80
    CPMA                 ; C24E: C7
    JRCM LC237           ; C24F: 3B 19 ; <REL 相対>
    RTN                  ; C251: 37
LC252:
    LIB 0xF7             ; C252: 03 F7
    LIA 0xFF             ; C254: 02 FF
    CAL ROM_SETY_BA      ; C256: F1 EE ; <ROM ページ内コール>
    LIA 0x01             ; C258: 02 01
    PUSH                 ; C25A: 34
LC25B:
    LIA 0x3B             ; C25B: 02 3B
    PUSH                 ; C25D: 34
    LP 0x03              ; C25E: 83
LC25F:
    IY                   ; C25F: 06
    LDD                  ; C260: 57
    LIB 0xFF             ; C261: 03 FF
    SBM                  ; C263: 45
    MVDM                 ; C264: 53
    LOOP LC25F           ; C265: 2F 07 ; <REL 相対 (戻りバイト数はアセンブラが計算)>
    LP 0x06              ; C267: 86
    ADIM 0x04            ; C268: 70 04
    LOOP LC25B           ; C26A: 2F 10 ; <REL 相対 (戻りバイト数はアセンブラが計算)>
    JRM LC21C            ; C26C: 2D 51 ; <REL 相対>
LC26E:
    CALL LC372           ; C26E: 78 C3 72 ; <ABS 絶対アドレス>
    PUSH                 ; C271: 34
    IX                   ; C272: 04
    DXL                  ; C273: 25
    LP 0x19              ; C274: 99
    EXAM                 ; C275: DB
    CALL LC372           ; C276: 78 C3 72 ; <ABS 絶対アドレス>
    EXAB                 ; C279: DA
    POP                  ; C27A: 5B
    LP 0x03              ; C27B: 83
    CPMA                 ; C27C: C7
    JRCP LC285           ; C27D: 3A 07 ; <REL 相対>
    JRNZP LC289          ; C27F: 28 09 ; <REL 相対>
    LIA 0x00             ; C281: 02 00
    JRP LC28B            ; C283: 2C 07 ; <REL 相対>
LC285:
    LIA 0xFF             ; C285: 02 FF
    JRP LC28B            ; C287: 2C 03 ; <REL 相対>
LC289:
    LIA 0x01             ; C289: 02 01
LC28B:
    LP 0x19              ; C28B: 99
    CPIM 0x34            ; C28C: 63 34
    JRZP LC2A9           ; C28E: 38 1A ; <REL 相対>
    CPIM 0x33            ; C290: 63 33
    JRNZP LC297          ; C292: 28 04 ; <REL 相対>
    DECA                 ; C294: 43
    JRP LC2A9            ; C295: 2C 13 ; <REL 相対>
LC297:
    CPIM 0x32            ; C297: 63 32
    JRNZP LC29E          ; C299: 28 04 ; <REL 相対>
    INCA                 ; C29B: 42
    JRP LC2A9            ; C29C: 2C 0C ; <REL 相対>
LC29E:
    CPIM 0x84            ; C29E: 63 84
    JPNZ LC584           ; C2A0: 7C C5 84 ; <ABS 絶対アドレス>
    DECA                 ; C2A3: 43
    JPC LC4BD            ; C2A4: 7F C4 BD ; <ABS 絶対アドレス>
    JRP LC2AD            ; C2A7: 2C 05 ; <REL 相対>
LC2A9:
    DECA                 ; C2A9: 43
    JPNC LC4BD           ; C2AA: 7D C4 BD ; <ABS 絶対アドレス>
LC2AD:
    IX                   ; C2AD: 04
    DXL                  ; C2AE: 25
    CPIA 0x92            ; C2AF: 67 92
    JRZP LC2B4           ; C2B1: 38 02 ; <REL 相対>
    DX                   ; C2B3: 05
LC2B4:
    JP LC30E             ; C2B4: 79 C3 0E ; <ABS 絶対アドレス>
LC2B7:
    CAL ROM_PUSH_X       ; C2B7: F1 C7 ; <ROM ページ内コール>
    CAL ROM_PRINT        ; C2B9: F1 AF ; <ROM ページ内コール>
    CAL ROM_POP_X        ; C2BB: F1 D2 ; <ROM ページ内コール>
    JP LC3A9             ; C2BD: 79 C3 A9 ; <ABS 絶対アドレス>
LC2C0:
    LP 0x20              ; C2C0: A0
    ANIM 0x00            ; C2C1: 60 00
    NOPW                 ; C2C3: 4D
    CALL LC2D0           ; C2C4: 78 C2 D0 ; <ABS 絶対アドレス>
    JP LC3AA             ; C2C7: 79 C3 AA ; <ABS 絶対アドレス>
LC2CA:
    LIDP RAM_C6DA        ; C2CA: 10 C6 DA ; <ABS 絶対アドレス>
    LIA 0x00             ; C2CD: 02 00
    STD                  ; C2CF: 52
LC2D0:
    LIA 0x21             ; C2D0: 02 21
    JRP LC2D6            ; C2D2: 2C 03 ; <REL 相対>
LC2D4:
    LIA 0x00             ; C2D4: 02 00
LC2D6:
    LII 0x20             ; C2D6: 00 20
    LIDP TEXT_BUF        ; C2D8: 10 C7 B0 ; <ABS 絶対アドレス>
    FILD                 ; C2DB: 1F
    RTN                  ; C2DC: 37
    CALL LC2D4           ; C2DD: 78 C2 D4 ; <ABS 絶対アドレス>
    LIA 0x58             ; C2E0: 02 58
    STR                  ; C2E2: 32
    RTN                  ; C2E3: 37
LC2E4:
    LIDP PTR_SAVE        ; C2E4: 10 C6 B1 ; <ABS 絶対アドレス>
    LP 0x04              ; C2E7: 84
    LII 0x01             ; C2E8: 00 01
    EXWD                 ; C2EA: 19
    LP 0x15              ; C2EB: 95
    CPIM 0x10            ; C2EC: 63 10
    JRZP LC2F7           ; C2EE: 38 08 ; <REL 相対>
    LIP 0x5A             ; C2F0: 12 5A
    SBIM 0xF5            ; C2F2: 71 F5
    INCP                 ; C2F4: 50
    SBIM 0x01            ; C2F5: 71 01
LC2F7:
    RTN                  ; C2F7: 37
    SBIM 0xF5            ; C2F8: 71 F5
    INCP                 ; C2FA: 50
    SBIM 0x01            ; C2FB: 71 01
    RTN                  ; C2FD: 37
    MVW                  ; C2FE: 08
    LIP 0xF1             ; C2FF: 12 F1
    LP 0x0F              ; C301: 8F
    CAL ROM_PORTC_INIT   ; C302: F1 E0 ; <ROM ページ内コール>
    CALL LC59A           ; C304: 78 C5 9A ; <ABS 絶対アドレス>
LC307:
    IXL                  ; C307: 24
    CPIA 0xFF            ; C308: 67 FF
LC30A:
    JPZ LC580            ; C30A: 7E C5 80 ; <ABS 絶対アドレス>
    IX                   ; C30D: 04
LC30E:
    IXL                  ; C30E: 24
    TEST 0x08            ; C30F: 6B 08
    JPNZ LC58F           ; C311: 7C C5 8F ; <ABS 絶対アドレス>
    CPIA 0xFF            ; C314: 67 FF
    JRZM LC30A           ; C316: 39 0D ; <REL 相対>
    CPIA 0xD2            ; C318: 67 D2
    JRZM LC30E           ; C31A: 39 0D ; <REL 相対>
    CPIA 0x87            ; C31C: 67 87
    JRZM LC252           ; C31E: 39 CD ; <REL 相対>
    CPIA 0xD0            ; C320: 67 D0
    JRZM LC26E           ; C322: 39 B5 ; <REL 相対>
    CPIA 0xC1            ; C324: 67 C1
    JPZ LC200            ; C326: 7E C2 00 ; <ABS 絶対アドレス>
    CPIA 0xC9            ; C329: 67 C9
    JPZ LC21F            ; C32B: 7E C2 1F ; <ABS 絶対アドレス>
    CPIA 0x86            ; C32E: 67 86
    JPZ LC4BD            ; C330: 7E C4 BD ; <ABS 絶対アドレス>
    CPIA 0xD4            ; C333: 67 D4
    JRZM LC30A           ; C335: 39 2C ; <REL 相対>
    CPIA 0xDB            ; C337: 67 DB
    JRZP LC42F           ; C339: 38 F5 ; <REL 相対>
    CPIA 0x95            ; C33B: 67 95
    JRZP LC400           ; C33D: 38 C2 ; <REL 相対>
    CPIA 0xC5            ; C33F: 67 C5
    JRZP LC425           ; C341: 38 E3 ; <REL 相対>
    CPIA 0xA1            ; C343: 67 A1
    JRZP LC418           ; C345: 38 D2 ; <REL 相対>
    CPIA 0xD7            ; C347: 67 D7
    JPZ LC47B            ; C349: 7E C4 7B ; <ABS 絶対アドレス>
    CPIA 0x12            ; C34C: 67 12
    JPZ LC4BD            ; C34E: 7E C4 BD ; <ABS 絶対アドレス>
    CPIA 0xD5            ; C351: 67 D5
    JPZ LC4C9            ; C353: 7E C4 C9 ; <ABS 絶対アドレス>
    CPIA 0xD1            ; C356: 67 D1
    JPZ LC4D8            ; C358: 7E C4 D8 ; <ABS 絶対アドレス>
    CPIA 0xD6            ; C35B: 67 D6
    JRZP LC44E           ; C35D: 38 F0 ; <REL 相対>
    CPIA 0xAC            ; C35F: 67 AC
    JRZP LC457           ; C361: 38 F5 ; <REL 相対>
    CPIA 0x89            ; C363: 67 89
    JRNZP LC370          ; C365: 28 0A ; <REL 相対>
    CAL ROM_PUSH_X       ; C367: F1 C7 ; <ROM ページ内コール>
    CALL LC5D0           ; C369: 78 C5 D0 ; <ABS 絶対アドレス>
    CAL ROM_POP_X        ; C36C: F1 D2 ; <ROM ページ内コール>
    JRP LC3AA            ; C36E: 2C 3B ; <REL 相対>
LC370:
    JRP LC378            ; C370: 2C 07 ; <REL 相対>
LC372:
    CALL LC500           ; C372: 78 C5 00 ; <ABS 絶対アドレス>
    LP 0x10              ; C375: 90
    EXAM                 ; C376: DB
    RTN                  ; C377: 37
LC378:
    CPIA 0x51            ; C378: 67 51
    JPC LC4F1            ; C37A: 7F C4 F1 ; <ABS 絶対アドレス>
    CPIA 0x6B            ; C37D: 67 6B
    JPNC LC4F1           ; C37F: 7D C4 F1 ; <ABS 絶対アドレス>
    ADIA 0x35            ; C382: 74 35
    EXAB                 ; C384: DA
    IXL                  ; C385: 24
    CPIA 0x31            ; C386: 67 31
    JRNZP LC395          ; C388: 28 0C ; <REL 相対>
    LIDP LC391           ; C38A: 10 C3 91 ; <ABS 絶対アドレス>
    EXAB                 ; C38D: DA
    STD                  ; C38E: 52
    DB 0x10              ; C38F: 10  ; LIDP FIXED_VAR を分割 (途中にラベル)
LC390:
    DB 0xC6              ; C390: C6
LC391:
    DB 0x86              ; C391: 86
    LDD                  ; C392: 57
    EXAB                 ; C393: DA
    IX                   ; C394: 04
LC395:
    DX                   ; C395: 05
    IXL                  ; C396: 24
    CPIA 0x34            ; C397: 67 34
    JRZP LC39C           ; C399: 38 02 ; <REL 相対>
    DX                   ; C39B: 05
LC39C:
    LIDP LC3A6           ; C39C: 10 C3 A6 ; <ABS 絶対アドレス>
    EXAB                 ; C39F: DA
    STD                  ; C3A0: 52
    CALL LC500           ; C3A1: 78 C5 00 ; <ABS 絶対アドレス>
    DB 0x10, 0xC6        ; C3A4: 10 C6  ; LIDP FIXED_VAR_C を分割 (途中にラベル)
LC3A6:
    DB 0x88              ; C3A6: 88
    LP 0x10              ; C3A7: 90
    MVDM                 ; C3A8: 53
LC3A9:
    DX                   ; C3A9: 05
LC3AA:
    IXL                  ; C3AA: 24
    CPIA 0x1D            ; C3AB: 67 1D
    JPZ LC30E            ; C3AD: 7E C3 0E ; <ABS 絶対アドレス>
    DECA                 ; C3B0: 43
    JRCM LC307           ; C3B1: 3B AB ; <REL 相対>
    DX                   ; C3B3: 05
    JP LC30E             ; C3B4: 79 C3 0E ; <ABS 絶対アドレス>
    DB 0x00              ; C3B7: 00  ; LII 0x67 を分割 (途中にラベル)
LC3B8:
    DB 0x67              ; C3B8: 67
    JRZM LC390           ; C3B9: 39 2A ; <REL 相対>
    DX                   ; C3BB: 05
    CPIA 0x35            ; C3BC: 67 35
    JRNCP LC3C1          ; C3BE: 2A 02 ; <REL 相対>
    RTN                  ; C3C0: 37
LC3C1:
    CPIA 0x35            ; C3C1: 67 35
    JRNZP LC3CD          ; C3C3: 28 09 ; <REL 相対>
    CALL LC520           ; C3C5: 78 C5 20 ; <ABS 絶対アドレス>
    LP 0x10              ; C3C8: 90
    ADM                  ; C3C9: 44
    JP LC505             ; C3CA: 79 C5 05 ; <ABS 絶対アドレス>
LC3CD:
    CPIA 0x36            ; C3CD: 67 36
    JRNZP LC3D9          ; C3CF: 28 09 ; <REL 相対>
    CALL LC520           ; C3D1: 78 C5 20 ; <ABS 絶対アドレス>
    LP 0x10              ; C3D4: 90
    SBM                  ; C3D5: 45
    JP LC505             ; C3D6: 79 C5 05 ; <ABS 絶対アドレス>
LC3D9:
    CPIA 0x37            ; C3D9: 67 37
    JRNZP LC3F1          ; C3DB: 28 15 ; <REL 相対>
    CALL LC520           ; C3DD: 78 C5 20 ; <ABS 絶対アドレス>
    LP 0x10              ; C3E0: 90
    CPMA                 ; C3E1: C7
    JRNCP LC3E5          ; C3E2: 2A 02 ; <REL 相対>
    EXAM                 ; C3E4: DB
LC3E5:
    PUSH                 ; C3E5: 34
    LDM                  ; C3E6: 59
    ANIM 0x00            ; C3E7: 60 00
    NOPW                 ; C3E9: 4D
LC3EA:
    ADM                  ; C3EA: 44
    LOOP LC3EA           ; C3EB: 2F 02 ; <REL 相対 (戻りバイト数はアセンブラが計算)>
    SBM                  ; C3ED: 45
    JP LC505             ; C3EE: 79 C5 05 ; <ABS 絶対アドレス>
LC3F1:
    CALL LC4A0           ; C3F1: 78 C4 A0 ; <ABS 絶対アドレス>
    LIB 0x00             ; C3F4: 03 00
    LP 0x10              ; C3F6: 90
LC3F7:
    INCB                 ; C3F7: C2
    SBM                  ; C3F8: 45
    JRNCM LC3F7          ; C3F9: 2B 03 ; <REL 相対>
    DECB                 ; C3FB: C3
    EXAB                 ; C3FC: DA
    JP LC503             ; C3FD: 79 C5 03 ; <ABS 絶対アドレス>
LC400:
    CALL LC372           ; C400: 78 C3 72 ; <ABS 絶対アドレス>
    PUSH                 ; C403: 34
    CPIA 0x00            ; C404: 67 00
    JRZP LC40E           ; C406: 38 07 ; <REL 相対>
LC408:
    WAIT 0xC8            ; C408: 4E C8
    WAIT 0xFF            ; C40A: 4E FF
    WAIT 0xFF            ; C40C: 4E FF
LC40E:
    TEST 0x08            ; C40E: 6B 08
    JPNZ LC58F           ; C410: 7C C5 8F ; <ABS 絶対アドレス>
    LOOP LC408           ; C413: 2F 0C ; <REL 相対 (戻りバイト数はアセンブラが計算)>
    JP LC3A9             ; C415: 79 C3 A9 ; <ABS 絶対アドレス>
LC418:
    LIDP DISP_TOP        ; C418: 10 F8 00 ; <ABS 絶対アドレス>
    LDPC                 ; C41B: 56
    LII 0x3B             ; C41C: 00 3B
    FILD                 ; C41E: 1F
    LIDL 0x40            ; C41F: 11 40
    FILD                 ; C421: 1F
    JP LC2C0             ; C422: 79 C2 C0 ; <ABS 絶対アドレス>
LC425:
    LIDP VAR_AREA        ; C425: 10 C6 00 ; <ABS 絶対アドレス>
    LDPC                 ; C428: 56
    LII 0x9F             ; C429: 00 9F
    FILD                 ; C42B: 1F
    JP LC3AA             ; C42C: 79 C3 AA ; <ABS 絶対アドレス>
LC42F:
    CALL LC372           ; C42F: 78 C3 72 ; <ABS 絶対アドレス>
    LP 0x12              ; C432: 92
    EXAM                 ; C433: DB
    CALL LC372           ; C434: 78 C3 72 ; <ABS 絶対アドレス>
    PUSH                 ; C437: 34
    LP 0x12              ; C438: 92
    EXAM                 ; C439: DB
    LP 0x00              ; C43A: 80
    EXAM                 ; C43B: DB
LC43C:
    LIDP BEEP_BUF        ; C43C: 10 00 00 ; <ABS 絶対アドレス>
    LIA 0x51             ; C43F: 02 51
    CAL ROM_PORTC_OUT    ; C441: FF B1 ; <ROM ページ内コール>
    FILD                 ; C443: 1F
    LIA 0x41             ; C444: 02 41
    CAL ROM_PORTC_OUT    ; C446: FF B1 ; <ROM ページ内コール>
    FILD                 ; C448: 1F
    LOOP LC43C           ; C449: 2F 0E ; <REL 相対 (戻りバイト数はアセンブラが計算)>
    JP LC3A9             ; C44B: 79 C3 A9 ; <ABS 絶対アドレス>
LC44E:
    CAL ROM_PUSH_X       ; C44E: F1 C7 ; <ROM ページ内コール>
    CAL ROM_KEY_WAIT     ; C450: FD 0D ; <ROM ページ内コール>
    CAL ROM_POP_X        ; C452: F1 D2 ; <ROM ページ内コール>
    JP LC3AA             ; C454: 79 C3 AA ; <ABS 絶対アドレス>
LC457:
    CALL LC372           ; C457: 78 C3 72 ; <ABS 絶対アドレス>
    LP 0x12              ; C45A: 92
    EXAM                 ; C45B: DB
LC45C:
    LDM                  ; C45C: 59
    CPIA 0x3C            ; C45D: 67 3C
    JRCP LC466           ; C45F: 3A 06 ; <REL 相対>
    LP 0x03              ; C461: 83
    LIB 0xB7             ; C462: 03 B7
    SBM                  ; C464: 45
    EXAB                 ; C465: DA
LC466:
    LIB 0xF8             ; C466: 03 F8
    CAL ROM_SETY_BA1     ; C468: F1 F5 ; <ROM ページ内コール>
    CALL LC500           ; C46A: 78 C5 00 ; <ABS 絶対アドレス>
    IY                   ; C46D: 06
    MVDM                 ; C46E: 53
    LP 0x12              ; C46F: 92
    ADIM 0x01            ; C470: 70 01
    IX                   ; C472: 04
    DXL                  ; C473: 25
    CPIA 0x1B            ; C474: 67 1B
    JRZM LC45C           ; C476: 39 1B ; <REL 相対>
    JP LC3A9             ; C478: 79 C3 A9 ; <ABS 絶対アドレス>
LC47B:
    CALL LC500           ; C47B: 78 C5 00 ; <ABS 絶対アドレス>
    CAL ROM_PUSH_X       ; C47E: F1 C7 ; <ROM ページ内コール>
    CAL ROM_GET_TOP      ; C480: F1 8F ; <ROM ページ内コール>
    LP 0x10              ; C482: 90
    JRP LC489            ; C483: 2C 05 ; <REL 相対>
LC485:
    IXL                  ; C485: 24
    DECA                 ; C486: 43
    JRNCM LC485          ; C487: 2B 03 ; <REL 相対>
LC489:
    IXL                  ; C489: 24
    CPIA 0xFF            ; C48A: 67 FF
    JRZP LC497           ; C48C: 38 0A ; <REL 相対>
    IXL                  ; C48E: 24
    CPMA                 ; C48F: C7
    JRNZM LC485          ; C490: 29 0C ; <REL 相対>
    POP                  ; C492: 5B
    POP                  ; C493: 5B
    JP LC30E             ; C494: 79 C3 0E ; <ABS 絶対アドレス>
LC497:
    CAL ROM_POP_X        ; C497: F1 D2 ; <ROM ページ内コール>
    LIA 0x04             ; C499: 02 04
    LP 0x14              ; C49B: 94
    EXAM                 ; C49C: DB
    JP LC584             ; C49D: 79 C5 84 ; <ABS 絶対アドレス>
LC4A0:
    CALL LC520           ; C4A0: 78 C5 20 ; <ABS 絶対アドレス>
    CPIA 0x00            ; C4A3: 67 00
    JRZP LC4F8           ; C4A5: 38 52 ; <REL 相対>
    RTN                  ; C4A7: 37
LC4A8:
    CALL LC520           ; C4A8: 78 C5 20 ; <ABS 絶対アドレス>
    CPIA 0x3C            ; C4AB: 67 3C
    JRCP LC4B4           ; C4AD: 3A 06 ; <REL 相対>
    LP 0x03              ; C4AF: 83
    LIB 0xB7             ; C4B0: 03 B7
    SBM                  ; C4B2: 45
    EXAB                 ; C4B3: DA
LC4B4:
    LIDP LC4BA           ; C4B4: 10 C4 BA ; <ABS 絶対アドレス>
    STD                  ; C4B7: 52
    DB 0x10, 0xF8        ; C4B8: 10 F8  ; LIDP DISP_PEEK を分割 (途中にラベル)
LC4BA:
    DB 0x3B              ; C4BA: 3B
    LDD                  ; C4BB: 57
    RTN                  ; C4BC: 37
LC4BD:
    IXL                  ; C4BD: 24
    CPIA 0x86            ; C4BE: 67 86
    JRZP LC4C6           ; C4C0: 38 05 ; <REL 相対>
    DECA                 ; C4C2: 43
    JRNCM LC4BD          ; C4C3: 2B 07 ; <REL 相対>
    DX                   ; C4C5: 05
LC4C6:
    JP LC3AA             ; C4C6: 79 C3 AA ; <ABS 絶対アドレス>
LC4C9:
    LP 0x1E              ; C4C9: 9E
    LDM                  ; C4CA: 59
    DECA                 ; C4CB: 43
    JRNCP LC4D3          ; C4CC: 2A 06 ; <REL 相対>
    INCA                 ; C4CE: 42
    EXAM                 ; C4CF: DB
    JP LC3AA             ; C4D0: 79 C3 AA ; <ABS 絶対アドレス>
LC4D3:
    EXAM                 ; C4D3: DB
    CAL ROM_NEXT_RET     ; C4D4: F8 99 ; <ROM ページ内コール>
    JRP LC4E3            ; C4D6: 2C 0C ; <REL 相対>
LC4D8:
    CALL LC372           ; C4D8: 78 C3 72 ; <ABS 絶対アドレス>
    LP 0x1E              ; C4DB: 9E
    EXAM                 ; C4DC: DB
    LP 0x1C              ; C4DD: 9C
    LIQ 0x04             ; C4DE: 13 04
    LII 0x01             ; C4E0: 00 01
    MVW                  ; C4E2: 08
LC4E3:
    JP LC3A9             ; C4E3: 79 C3 A9 ; <ABS 絶対アドレス>
    CALL LC2CA           ; C4E6: 78 C2 CA ; <ABS 絶対アドレス>
    LIA 0x00             ; C4E9: 02 00
    LP 0x1E              ; C4EB: 9E
    EXAM                 ; C4EC: DB
    RTN                  ; C4ED: 37
    LII 0x00             ; C4EE: 00 00
    DB 0x00              ; C4F0: 00  ; LII 0x02 を分割 (途中にラベル)
LC4F1:
    DB 0x02              ; C4F1: 02
    DB 0x01              ; C4F2: 01  ; LIJ 0x94 を分割 (途中にラベル)
LC4F3:
    DB 0x94              ; C4F3: 94
    EXAM                 ; C4F4: DB
    JP LC584             ; C4F5: 79 C5 84 ; <ABS 絶対アドレス>
LC4F8:
    LIA 0x02             ; C4F8: 02 02
    JP LC4F3             ; C4FA: 79 C4 F3 ; <ABS 絶対アドレス>
LC4FD:
    LIA 0x01             ; C4FD: 02 01
    RTN                  ; C4FF: 37
LC500:
    CALL LC520           ; C500: 78 C5 20 ; <ABS 絶対アドレス>
LC503:
    LP 0x10              ; C503: 90
    EXAM                 ; C504: DB
LC505:
    IXL                  ; C505: 24
    CPIA 0x81            ; C506: 67 81
    JRNZP LC511          ; C508: 28 08 ; <REL 相対>
    CALL LC520           ; C50A: 78 C5 20 ; <ABS 絶対アドレス>
    LP 0x10              ; C50D: 90
    ANMA                 ; C50E: 46
    JRM LC505            ; C50F: 2D 0B ; <REL 相対>
LC511:
    CPIA 0x85            ; C511: 67 85
    JRNZP LC51C          ; C513: 28 08 ; <REL 相対>
    CALL LC520           ; C515: 78 C5 20 ; <ABS 絶対アドレス>
    LP 0x10              ; C518: 90
    ORMA                 ; C519: 47
    JRM LC505            ; C51A: 2D 16 ; <REL 相対>
LC51C:
    JP LC3B8             ; C51C: 79 C3 B8 ; <ABS 絶対アドレス>
    DB 0x00              ; C51F: 00  ; LII 0x24 を分割 (途中にラベル)
LC520:
    DB 0x24              ; C520: 24
    CPIA 0xAF            ; C521: 67 AF
    JPZ LC4A8            ; C523: 7E C4 A8 ; <ABS 絶対アドレス>
    CPIA 0xAE            ; C526: 67 AE
    JPZ LC227            ; C528: 7E C2 27 ; <ABS 絶対アドレス>
    DX                   ; C52B: 05
    IXL                  ; C52C: 24
    CPIA 0x8A            ; C52D: 67 8A
    JRNZP LC53C          ; C52F: 28 0C ; <REL 相対>
    CAL ROM_PUSH_X       ; C531: F1 C7 ; <ROM ページ内コール>
    CAL ROM_INKEY        ; C533: FF 44 ; <ROM ページ内コール>
    LP 0x10              ; C535: 90
    EXAM                 ; C536: DB
    CAL ROM_POP_X        ; C537: F1 D2 ; <ROM ページ内コール>
    LP 0x10              ; C539: 90
    EXAM                 ; C53A: DB
    RTN                  ; C53B: 37
LC53C:
    CPIA 0x12            ; C53C: 67 12
    JRNZP LC543          ; C53E: 28 04 ; <REL 相対>
LC540:
    IXL                  ; C540: 24
    IX                   ; C541: 04
    RTN                  ; C542: 37
LC543:
    CPIA 0x4B            ; C543: 67 4B
    JRZM LC4FD           ; C545: 39 49 ; <REL 相対>
    CPIA 0x1F            ; C547: 67 1F
    JRZP LC54C           ; C549: 38 02 ; <REL 相対>
    DX                   ; C54B: 05
LC54C:
    JP LC5A0             ; C54C: 79 C5 A0 ; <ABS 絶対アドレス>
    DB 0x00              ; C54F: 00  ; LII 0x04 を分割 (途中にラベル)
LC550:
    DB 0x04              ; C550: 04
    IXL                  ; C551: 24
    CPIA 0x31            ; C552: 67 31
    JPZ LC56F            ; C554: 7E C5 6F ; <ABS 絶対アドレス>
    DX                   ; C557: 05
    EXAM                 ; C558: DB
    RTN                  ; C559: 37
    CALL LC540           ; C55A: 78 C5 40 ; <ABS 絶対アドレス>
    LP 0x10              ; C55D: 90
    EXAM                 ; C55E: DB
    RTN                  ; C55F: 37
LC560:
    DXL                  ; C560: 25
    SBIA 0x51            ; C561: 75 51
    JPC LC4F1            ; C563: 7F C4 F1 ; <ABS 絶対アドレス>
    CPIA 0x1A            ; C566: 67 1A
    JPNC LC4F1           ; C568: 7D C4 F1 ; <ABS 絶対アドレス>
    LP 0x20              ; C56B: A0
    EXAM                 ; C56C: DB
    ADIM 0x86            ; C56D: 70 86
LC56F:
    LIDP LC575           ; C56F: 10 C5 75 ; <ABS 絶対アドレス>
    MVDM                 ; C572: 53
    DB 0x10, 0xC6        ; C573: 10 C6  ; LIDP FIXED_VAR_C を分割 (途中にラベル)
LC575:
    DB 0x88              ; C575: 88
    MVMD                 ; C576: 55
    IXL                  ; C577: 24
    CPIA 0x31            ; C578: 67 31
    JRZM LC56F           ; C57A: 39 0C ; <REL 相対>
    DX                   ; C57C: 05
    EXAM                 ; C57D: DB
    RTN                  ; C57E: 37
    DB 0x00              ; C57F: 00  ; LII 0x79 を分割 (途中にラベル)
LC580:
    DB 0x79              ; C580: 79
    INCB                 ; C581: C2
    OUTB                 ; C582: DD
    RTN                  ; C583: 37
LC584:
    CALL LC2E4           ; C584: 78 C2 E4 ; <ABS 絶対アドレス>
    LIA 0x58             ; C587: 02 58
    STR                  ; C589: 32
    POP                  ; C58A: 5B
    INCA                 ; C58B: 42
    PUSH                 ; C58C: 34
    SC                   ; C58D: D0
    RTN                  ; C58E: 37
LC58F:
    CALL LC2E4           ; C58F: 78 C2 E4 ; <ABS 絶対アドレス>
    LIA 0x58             ; C592: 02 58
    STR                  ; C594: 32
    LP 0x15              ; C595: 95
    LIA 0x30             ; C596: 02 30
    EXAM                 ; C598: DB
    RTN                  ; C599: 37
LC59A:
    LP 0x1E              ; C59A: 9E
    ANIM 0x00            ; C59B: 60 00
    JP LC2CA             ; C59D: 79 C2 CA ; <ABS 絶対アドレス>
LC5A0:
    IX                   ; C5A0: 04
    IXL                  ; C5A1: 24
    CPIA 0x57            ; C5A2: 67 57
    JRNCP LC5CD          ; C5A4: 2A 28 ; <REL 相対>
    CPIA 0x40            ; C5A6: 67 40
    JRCP LC5CD           ; C5A8: 3A 24 ; <REL 相対>
    SBIA 0x40            ; C5AA: 75 40
    CPIA 0x0A            ; C5AC: 67 0A
    JRCP LC5B2           ; C5AE: 3A 03 ; <REL 相対>
    SBIA 0x07            ; C5B0: 75 07
LC5B2:
    LP 0x20              ; C5B2: A0
    EXAM                 ; C5B3: DB
    DXL                  ; C5B4: 25
    CPIA 0x57            ; C5B5: 67 57
    JPNC LC4F1           ; C5B7: 7D C4 F1 ; <ABS 絶対アドレス>
    NOPW                 ; C5BA: 4D
    CPIA 0x40            ; C5BB: 67 40
    JPC LC4F1            ; C5BD: 7F C4 F1 ; <ABS 絶対アドレス>
    SBIA 0x40            ; C5C0: 75 40
    CPIA 0x0A            ; C5C2: 67 0A
    JRCP LC5C8           ; C5C4: 3A 03 ; <REL 相対>
    SBIA 0x07            ; C5C6: 75 07
LC5C8:
    SWP                  ; C5C8: 58
    ADM                  ; C5C9: 44
    JP LC550             ; C5CA: 79 C5 50 ; <ABS 絶対アドレス>
LC5CD:
    JP LC560             ; C5CD: 79 C5 60 ; <ABS 絶対アドレス>

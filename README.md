# PC-1245 PC Interpreter ディスアセンブル

- 入力: `pc-int.dmp`（アドレス付き16進ダンプ、行末はバイト列のチェックサム）
- 範囲: 0xC200–0xC5CF、976バイト、61行すべてチェックサム一致（バイト列の総和 & 0xFF）
- 方式: pokecom-go-plus の Sc61860Disassembler / InstructionSet / Decoder を Python に移植して線形スイープ
- 結果: 560命令、未定義命令・DBフォールバックなし、最終命令境界でちょうど終了

## ファイル
- `pc-int.asm` — Studio の renderAssembly 形式（ORG 0xC200、右コメントにアドレスとバイト列）
- `pc-int-labeled.lst` — 分岐・コール先にラベル Lxxxx を付けた読み用リスト
- `pc-int.bin` — ダンプから復元した生バイナリ
- `disasm.py` — 変換スクリプト

## 気づき
- 外部への呼び出し: ROM 側 CAL（0x118F, 0x11AF, 0x11C7, 0x11D2, 0x11E0, 0x11EE, 0x11F5, 0x11F9, 0x1899, 0x1D0D, 0x1F44, 0x1FB1 など）
- 0xC369 に `CALL 0xC5D0` があり、ダンプ末尾（0xC5CF）の直後を指す。続きが C5D0 以降にも存在する可能性あり

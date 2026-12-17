# SP601 擴充腳位說明：FMC-LPC 七段顯示器子板

這份文件說明 FPGATwin 在 SP601 上**額外規劃**的擴充硬體：接在 FMC-LPC 連接器（J1）的自製子板，上面有一組 4 位數掃描式七段顯示器與 4 顆 1 位數七段顯示器。這些顯示器**不是 SP601 原生硬體**；模擬器依這裡的腳位模擬它們，實體子板請照同樣的腳位接線，設計就能直接燒錄使用。

- 模擬器的定義檔：[`src/fpgatwin/boards/xilinx_sp601/board.yaml`](../src/fpgatwin/boards/xilinx_sp601/board.yaml)（`seg7_scan`、`seg7_static`）
- 範例設計與完整 UCF：[`examples/sp601_seg7`](../examples/sp601_seg7)
- 連接器位置與 LA 網路名稱依「SP601 to 擴充子板 LUT」對照表

> ⚠️ 對照表原文提醒：**請務必先將子板移除，再開啟母板電源。**

## 總覽

| 項目 | 內容 |
| :--- | :--- |
| 連接器 | SP601 FMC-LPC（J1），使用排針第 1、2 排 |
| 顯示器類型 | 共陽極（common anode） |
| 段腳 a–g、dp | **0 = 亮**，1 = 暗 |
| 掃描線 DIG0–DIG3 | **0 = 選到該位數**，1 = 不選 |
| 使用腳位數 | 44（4 位數 12 支 + 4 顆 1 位數 32 支） |
| I/O 電壓 | FMC LA 線屬於 VADJ 電源區，SP601 為 2.5 V，UCF 使用 `IOSTANDARD = LVCMOS25` |
| 位數順序 | 由左到右：DIG0、DIG1、DIG2、DIG3；HEX0、HEX1、HEX2、HEX3 |

段的位置（標準七段排列）：

```text
   ─a─
  │   │
  f   b
  │   │
   ─g─
  │   │
  e   c
  │   │
   ─d─  ● dp
```

## 1. 4 位數七段顯示器（掃描式）

8 支段腳由 4 個位數共用，4 條掃描線輪流選一個位數。設計要自己做掃描（例如每約 1 ms 換一位數）；模擬器會依實際點亮時間呈現亮度，掃描太慢會看到閃爍。

| 功能 | FPGA 腳位 | 連接器位置 | FMC 網路 |
| :--- | :---: | :---: | :--- |
| a | V15 | 1-2 | LA32_N |
| b | U15 | 1-3 | LA32_P |
| c | V12 | 1-4 | LA30_N |
| d | T12 | 1-5 | LA30_P |
| e | V11 | 1-6 | LA28_N |
| f | U11 | 1-7 | LA28_P |
| g | V8 | 1-8 | LA24_N |
| dp | U8 | 1-9 | LA24_P |
| DIG0（最左） | V4 | 1-10 | LA21_N |
| DIG1 | T4 | 1-11 | LA21_P |
| DIG2 | P7 | 1-12 | LA19_N |
| DIG3（最右） | N6 | 1-13 | LA19_P |

## 2. 1 位數七段顯示器 ×4（靜態）

每顆各自 8 支腳，不需要掃描，輸出什麼就一直顯示什麼。

| 段 | HEX0 腳位 | 位置 | 網路 | HEX1 腳位 | 位置 | 網路 |
| :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| a | F9 | 1-14 | LA15_N | A15 | 1-22 | LA02_N |
| b | G9 | 1-15 | LA15_P | C15 | 1-23 | LA02_P |
| c | A12 | 1-16 | LA11_N | N9 | 2-4 | LA33_N |
| d | B12 | 1-17 | LA11_P | M10 | 2-5 | LA33_P |
| e | E8 | 1-18 | LA07_N | V6 | 2-6 | LA31_N |
| f | E7 | 1-19 | LA07_P | T6 | 2-7 | LA31_P |
| g | A16 | 1-20 | LA04_N | N8 | 2-8 | LA29_N |
| dp | B16 | 1-21 | LA04_P | M8 | 2-9 | LA29_P |

| 段 | HEX2 腳位 | 位置 | 網路 | HEX3 腳位 | 位置 | 網路 |
| :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| a | N11 | 2-10 | LA25_N | C6 | 2-18 | LA12_N |
| b | M11 | 2-11 | LA25_P | D6 | 2-19 | LA12_P |
| c | T7 | 2-12 | LA22_N | E11 | 2-20 | LA08_N |
| d | R7 | 2-13 | LA22_P | F11 | 2-21 | LA08_P |
| e | P8 | 2-14 | LA20_N | A13 | 2-22 | LA03_N |
| f | N7 | 2-15 | LA20_P | C13 | 2-23 | LA03_P |
| g | A7 | 2-16 | LA16_N | C9 | 2-24 | LA00_N_CC |
| dp | C7 | 2-17 | LA16_P | D9 | 2-25 | LA00_P_CC |

## 3. 依連接器排列（接線用）

### 第 1 排

| 位置 | 網路 | FPGA | 用途 |
| :---: | :--- | :---: | :--- |
| 1-1 | +12V_FMC | — | 電源，不使用 |
| 1-2 | LA32_N | V15 | 掃描式 a |
| 1-3 | LA32_P | U15 | 掃描式 b |
| 1-4 | LA30_N | V12 | 掃描式 c |
| 1-5 | LA30_P | T12 | 掃描式 d |
| 1-6 | LA28_N | V11 | 掃描式 e |
| 1-7 | LA28_P | U11 | 掃描式 f |
| 1-8 | LA24_N | V8 | 掃描式 g |
| 1-9 | LA24_P | U8 | 掃描式 dp |
| 1-10 | LA21_N | V4 | DIG0 |
| 1-11 | LA21_P | T4 | DIG1 |
| 1-12 | LA19_N | P7 | DIG2 |
| 1-13 | LA19_P | N6 | DIG3 |
| 1-14 | LA15_N | F9 | HEX0 a |
| 1-15 | LA15_P | G9 | HEX0 b |
| 1-16 | LA11_N | A12 | HEX0 c |
| 1-17 | LA11_P | B12 | HEX0 d |
| 1-18 | LA07_N | E8 | HEX0 e |
| 1-19 | LA07_P | E7 | HEX0 f |
| 1-20 | LA04_N | A16 | HEX0 g |
| 1-21 | LA04_P | B16 | HEX0 dp |
| 1-22 | LA02_N | A15 | HEX1 a |
| 1-23 | LA02_P | C15 | HEX1 b |
| 1-24、1-25 | M2C_N / M2C_P | — | 不使用 |

### 第 2 排

| 位置 | 網路 | FPGA | 用途 |
| :---: | :--- | :---: | :--- |
| 2-1 | GND | — | 地 |
| 2-2、2-3 | +ADJ（2.5 V） | — | VADJ 電源 |
| 2-4 | LA33_N | N9 | HEX1 c |
| 2-5 | LA33_P | M10 | HEX1 d |
| 2-6 | LA31_N | V6 | HEX1 e |
| 2-7 | LA31_P | T6 | HEX1 f |
| 2-8 | LA29_N | N8 | HEX1 g |
| 2-9 | LA29_P | M8 | HEX1 dp |
| 2-10 | LA25_N | N11 | HEX2 a |
| 2-11 | LA25_P | M11 | HEX2 b |
| 2-12 | LA22_N | T7 | HEX2 c |
| 2-13 | LA22_P | R7 | HEX2 d |
| 2-14 | LA20_N | P8 | HEX2 e |
| 2-15 | LA20_P | N7 | HEX2 f |
| 2-16 | LA16_N | A7 | HEX2 g |
| 2-17 | LA16_P | C7 | HEX2 dp |
| 2-18 | LA12_N | C6 | HEX3 a |
| 2-19 | LA12_P | D6 | HEX3 b |
| 2-20 | LA08_N | E11 | HEX3 c |
| 2-21 | LA08_P | F11 | HEX3 d |
| 2-22 | LA03_N | A13 | HEX3 e |
| 2-23 | LA03_P | C13 | HEX3 f |
| 2-24 | LA00_N_CC | C9 | HEX3 g |
| 2-25 | LA00_P_CC | D9 | HEX3 dp |

### 尚未使用的 I/O（第 3、4 排，共 24 支）

之後擴充其他周邊時可以使用。模擬器目前**沒有**模擬這些腳位；設計把 port 接到這裡時，`fpgatwin build` 會警告「pin is not modelled on this board」。

| 位置 | 網路 | FPGA | 位置 | 網路 | FPGA |
| :---: | :--- | :---: | :---: | :--- | :---: |
| 3-8 | LA26_N | V7 | 4-9 | LA27_N | T11 |
| 3-9 | LA26_P | U7 | 4-10 | LA27_P | R11 |
| 3-10 | LA23_N | P6 | 4-11 | LA18_N | T10 |
| 3-11 | LA23_P | N5 | 4-12 | LA18_P | R10 |
| 3-12 | LA17_N | T8 | 4-13 | LA14_N | A2 |
| 3-13 | LA17_P | R8 | 4-14 | LA14_P | B2 |
| 3-14 | LA13_N | A11 | 4-15 | LA10_N | C8 |
| 3-15 | LA13_P | B11 | 4-16 | LA10_P | D8 |
| 3-16 | LA09_N | F10 | 4-17 | LA06_N | C12 |
| 3-17 | LA09_P | G11 | 4-18 | LA06_P | D12 |
| 3-18 | LA05_N | A14 | 4-19 | LA01_N | C11 |
| 3-19 | LA05_P | B14 | 4-20 | LA01_P | D11 |

第 3 排的 3-1～3-7 為 +ADJ（2.5 V）與 +3V3_FMC 電源腳。

## 4. UCF 寫法

段的位元順序建議 `<0>` = a … `<6>` = g、`<7>` = dp，與範例相同。完整檔案見 [`examples/sp601_seg7/seg7_demo.ucf`](../examples/sp601_seg7/seg7_demo.ucf)，以下為片段：

```ucf
# 4 位數掃描式
NET "SEG<0>" LOC = V15 | IOSTANDARD = LVCMOS25;   # a
NET "SEG<1>" LOC = U15 | IOSTANDARD = LVCMOS25;   # b
NET "SEG<2>" LOC = V12 | IOSTANDARD = LVCMOS25;   # c
NET "SEG<3>" LOC = T12 | IOSTANDARD = LVCMOS25;   # d
NET "SEG<4>" LOC = V11 | IOSTANDARD = LVCMOS25;   # e
NET "SEG<5>" LOC = U11 | IOSTANDARD = LVCMOS25;   # f
NET "SEG<6>" LOC = V8  | IOSTANDARD = LVCMOS25;   # g
NET "SEG<7>" LOC = U8  | IOSTANDARD = LVCMOS25;   # dp
NET "DIG<0>" LOC = V4  | IOSTANDARD = LVCMOS25;   # 最左
NET "DIG<1>" LOC = T4  | IOSTANDARD = LVCMOS25;
NET "DIG<2>" LOC = P7  | IOSTANDARD = LVCMOS25;
NET "DIG<3>" LOC = N6  | IOSTANDARD = LVCMOS25;   # 最右

# 1 位數（以 HEX0 為例，HEX1–HEX3 依上表）
NET "HEX0<0>" LOC = F9  | IOSTANDARD = LVCMOS25;  # a
NET "HEX0<1>" LOC = G9  | IOSTANDARD = LVCMOS25;  # b
NET "HEX0<2>" LOC = A12 | IOSTANDARD = LVCMOS25;  # c
NET "HEX0<3>" LOC = B12 | IOSTANDARD = LVCMOS25;  # d
NET "HEX0<4>" LOC = E8  | IOSTANDARD = LVCMOS25;  # e
NET "HEX0<5>" LOC = E7  | IOSTANDARD = LVCMOS25;  # f
NET "HEX0<6>" LOC = A16 | IOSTANDARD = LVCMOS25;  # g
NET "HEX0<7>" LOC = B16 | IOSTANDARD = LVCMOS25;  # dp
```

Verilog 端，共陽極要把「1 = 亮」的段碼反相後輸出：

```verilog
assign SEG = ~{dp_on, seg_abcdefg_on};   // {dp, g, f, e, d, c, b, a}
assign DIG = ~(4'b0001 << pos);          // pos = 0..3，0 = 選到
```

## 5. 模擬器的行為

- 段腳與掃描線只要有一支接到設計，網頁「七段顯示器」區就會顯示該組；完全沒接的那組會變淡。
- 掃描式：每段的亮度 = 「段腳為 0 且該位數掃描線為 0」的時間比例 × 4，所以正常掃描時看起來是全亮；約每 10 ms 更新一次。
- 靜態式：亮度 = 段腳為 0 的時間比例（用 PWM 調暗也看得出來）。
- 把設計的**輸入** port 接到這些腳位不會被模擬，`fpgatwin build` 會顯示警告。
- 模擬只驗證邏輯，不檢查電流、電壓或驅動能力。

## 6. 實體接線注意事項

以下是製作實體子板時需要自行確認的事項，模擬器不會檢查：

- FPGA 腳位不適合直接提供整顆顯示器的電流：段腳應串聯限流電阻，掃描線（共陽極的公共端）通常要經過電晶體驅動。
- 若加了電晶體驅動，掃描線的有效電位可能反過來（例如 NPN 驅動時為 1 = 選到）。這時要改 `board.yaml` 的 `digit_active_high`，或在設計裡把 DIG 反相。
- FMC LA 線的 I/O 電壓由 VADJ 決定（SP601 為 2.5 V），顯示器與驅動電路的電壓要與此相容。
- 依對照表的提醒，插拔子板前先關閉母板電源。

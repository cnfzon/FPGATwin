// SP601 七段顯示器範例（FMC-LPC 擴充子板）：每 0.1 秒加一的計數器 n
//   4 位數掃描式顯示器：n 的十進位，格式 SSS.T（秒.十分之一秒），約 206 Hz 掃描
//   4 顆 1 位數顯示器：n 的十六進位（HEX0 為最高位）
//   LED 顯示 n 的低 4 位元；SW8.1 打開時暫停，CPU_RESET 清除
// 顯示器為共陽極：段腳與掃描線都是 0 = 亮 / 選到。

module seg7_demo #(
    parameter integer TICK = 2_700_000   // 27 MHz 時 0.1 秒
) (
    input  wire       USER_CLOCK,
    input  wire       CPU_RESET,
    /* verilator lint_off UNUSEDSIGNAL */  // 只用到 SW8.1
    input  wire [3:0] GPIO_SWITCH,
    /* verilator lint_on UNUSEDSIGNAL */
    output wire [3:0] GPIO_LED,
    output wire [7:0] SEG,               // {dp, g, f, e, d, c, b, a}，掃描式共用
    output wire [3:0] DIG,               // 掃描線，DIG[0] 為最左位數
    output wire [7:0] HEX0, HEX1, HEX2, HEX3
);
    // ---- tick 與計數 ------------------------------------------------------------------
    reg [21:0] div = 22'd0;
    reg [15:0] n = 16'd0;                // 二進位計數（十六進位顯示用）
    reg [3:0]  bcd [0:3];                // 十進位計數，bcd[0] 為最高位
    integer i;
    initial for (i = 0; i < 4; i = i + 1) bcd[i] = 4'd0;

    wire tick = (div == TICK[21:0] - 22'd1);

    always @(posedge USER_CLOCK) begin
        if (CPU_RESET) begin
            div <= 22'd0;
            n   <= 16'd0;
            for (i = 0; i < 4; i = i + 1) bcd[i] <= 4'd0;
        end else if (!GPIO_SWITCH[0]) begin
            div <= tick ? 22'd0 : div + 22'd1;
            if (tick) begin
                n <= n + 16'd1;
                // 十進位進位：從最低位 bcd[3] 往上
                if (bcd[3] != 4'd9) bcd[3] <= bcd[3] + 4'd1;
                else begin
                    bcd[3] <= 4'd0;
                    if (bcd[2] != 4'd9) bcd[2] <= bcd[2] + 4'd1;
                    else begin
                        bcd[2] <= 4'd0;
                        if (bcd[1] != 4'd9) bcd[1] <= bcd[1] + 4'd1;
                        else begin
                            bcd[1] <= 4'd0;
                            bcd[0] <= (bcd[0] == 4'd9) ? 4'd0 : bcd[0] + 4'd1;
                        end
                    end
                end
            end
        end
    end

    // ---- 段碼：輸入 0..F，輸出 {g,f,e,d,c,b,a}，1 = 亮 -------------------------------
    function [6:0] seg_of(input [3:0] v);
        case (v)
            4'h0: seg_of = 7'b0111111;  4'h1: seg_of = 7'b0000110;
            4'h2: seg_of = 7'b1011011;  4'h3: seg_of = 7'b1001111;
            4'h4: seg_of = 7'b1100110;  4'h5: seg_of = 7'b1101101;
            4'h6: seg_of = 7'b1111101;  4'h7: seg_of = 7'b0000111;
            4'h8: seg_of = 7'b1111111;  4'h9: seg_of = 7'b1101111;
            4'hA: seg_of = 7'b1110111;  4'hB: seg_of = 7'b1111100;
            4'hC: seg_of = 7'b0111001;  4'hD: seg_of = 7'b1011110;
            4'hE: seg_of = 7'b1111001;  default: seg_of = 7'b1110001;  // F
        endcase
    endfunction

    // ---- 掃描：每 2^15 個時脈換一位數（27 MHz / 2^15 / 4 ≈ 206 Hz 更新整排）--------
    reg [16:0] scan = 17'd0;
    always @(posedge USER_CLOCK) scan <= scan + 17'd1;
    wire [1:0] pos = scan[16:15];

    wire [3:0] cur = bcd[pos];
    wire       dp  = (pos == 2'd2);      // SSS.T：小數點在第 3 位數
    assign SEG = ~{dp, seg_of(cur)};     // 共陽極：0 = 亮
    assign DIG = ~(4'b0001 << pos);      // 0 = 選到

    // ---- 靜態顯示：n 的四個十六進位位數，小數點不亮 -------------------------------------
    assign HEX0 = ~{1'b0, seg_of(n[15:12])};
    assign HEX1 = ~{1'b0, seg_of(n[11:8])};
    assign HEX2 = ~{1'b0, seg_of(n[7:4])};
    assign HEX3 = ~{1'b0, seg_of(n[3:0])};

    assign GPIO_LED = n[3:0];

endmodule

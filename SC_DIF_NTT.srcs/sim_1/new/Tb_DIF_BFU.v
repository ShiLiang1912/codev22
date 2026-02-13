`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 2026/02/13 01:41:48
// Design Name: 
// Module Name: Tb_DIF_BFU
// Project Name: 
// Target Devices: 
// Tool Versions: 

`timescale 1ns /1ns


/*

Date     : 2023/07/09
Author   : XY
Function : 验证模乘器功�?

功能初步测试正�'    

	
*/

module Tb_DIF_BFU();



reg                   clk    ;           
reg                   rstn   ;        
reg SC_singal;

reg  [`DW-1:0] a_in   ;  
reg  [`DW-1:0] b_in   ;
reg  [`DW-1:0] Tw_in  ;
wire [`DW-1:0] a_out  ;
wire [`DW-1:0] b_out  ;




// 周期�?10ns
always #5 clk = ~clk;



initial
begin
        SC_singal = 1;
        clk       <= 1'b1   ;
        rstn<=1'b0   ;
        a_in<={30'd0, 30'd0};
        b_in<={30'd0, 30'd0};
        Tw_in<={30'd0, 30'd0};
        #15 
        rstn<=1'd1   ;
        #5 
        a_in<={30'd1044, 30'd556677};
        b_in<={30'd899567, 30'd37695};
        Tw_in<={30'd1012022445, 30'd1012022445};
        
        #30
         repeat (6) @(posedge clk);#1
         $display("SC = 1 --> a_out_H = %d", a_out[`DW-1 : `SUB_DW]);
        $display("SC = 1 --> a_out_L = %d", a_out[`SUB_DW-1 : 0  ]);
        $display("SC = 1 --> b_out_H = %d", b_out[`DW-1 : `SUB_DW]);
        $display("SC = 1 --> b_out_L = %d", b_out[`SUB_DW-1 : 0  ]);      
        
         
        #50 
        a_in<={30'd649, 30'd6714};
        b_in<={30'd5999, 30'd67961664};
        Tw_in<={30'd790395049, 30'd790395049};
        
        
         repeat (6) @(posedge clk);#1
         $display("SC = 1 --> a_out_H = %d", a_out[`DW-1 : `SUB_DW]);
        $display("SC = 1 --> a_out_L = %d", a_out[`SUB_DW-1 : 0  ]);
        $display("SC = 1 --> b_out_H = %d", b_out[`DW-1 : `SUB_DW]);
        $display("SC = 1 --> b_out_L = %d", b_out[`SUB_DW-1 : 0  ]);  
#200

$finish;


end

DIF_BFU  DIF_BFU(
.clk   (clk   ),
.rstn  (rstn  ),
.SC_singal (SC_singal), 
.a_in  (a_in  ),   // 上支输入
.b_in  (b_in  ),   // 下支输入
.Tw_in (Tw_in ),   // 旋转因子
.a_out (a_out ),
.b_out (b_out )

);




endmodule



`timescale 1ns /1ns
`include "Four_step_NTT_parameter.vh"

/*

Date     : 2023/07/09
Author   : XY
Function : 
1. 铦跺舰鍗曞厓閲囩敤鎸夋椂鍩熸娊鍙栫殑鏂瑰紡鏋勯?狅紝鍗矰IT_BFU
    
    Out_1 = (a + b*w) mod P
    Out_2 = (a - b*w) mod P
//one mod mul +one mod add +one mod sub
*/


module DIT_BFU(
input wire clk,
input wire rstn,
input  wire SC_singal        ,
input wire [`DW-1:0]  a_in ,   // 涓婃敮杈撳叆
input wire [`DW-1:0]  b_in ,   // 涓嬫敮杈撳叆
input wire [`DW-1:0]  Tw_in,   // 鏃嬭浆鍥犲瓙
output wire [`DW-1:0]  a_out ,
output wire [`DW-1:0]  b_out

);

reg  [`DW-1:0]  A_in_r, A_in_r1, A_in_r2, A_in_r3, A_in_r4;
reg  [`DW-1:0]  B_in_r, Tw_in_r;
wire [`DW-1:0]  x_mul_in,  y_mul_in;
wire [`DW-1:0]  x_add_in,  y_add_in;
wire [`DW-1:0]  x_sub_in,  y_sub_in;
wire [`DW-1:0]  z_add_out, z_sub_out, z_mul_out;



always@(posedge clk or negedge rstn)
begin
  if(!rstn) 
    begin
	  A_in_r   <= 0;
	  A_in_r1  <= 0;
	  A_in_r2  <= 0;
	  A_in_r3  <= 0;	
	  A_in_r4  <= 0;	  
	  B_in_r   <= 0;	  
	  Tw_in_r  <= 0;	  
    end
  else
    begin
	  A_in_r    <= a_in;
	  A_in_r1   <= A_in_r;
	  A_in_r2   <= A_in_r1;
	  A_in_r3   <= A_in_r2;	
	  A_in_r4   <= A_in_r3;		  
	  B_in_r    <= b_in;
	  Tw_in_r   <= Tw_in;
	end
end




// 先执行乘法，把旋转因子乘以B
assign x_mul_in = B_in_r;
assign y_mul_in = Tw_in_r;




SC_mod_mul SC_mod_mul(
.clk       (clk       ),
.rstn      (rstn      ),
.x_mul_in  (x_mul_in  ),
.y_mul_in  (y_mul_in  ),
.SC_singal (SC_singal ),  // SC_singal = 1 ，2个SUB_DW数据并行；
.z_mul_out (z_mul_out )
);




// 执行加法，（A + B*Tw）mod M
assign x_add_in = A_in_r4;  //挡3拍，保证加减法的两个输入同时到，分析波形时直观一点
assign y_add_in = z_mul_out;




SC_mod_add SC_mod_add(
.clk       (clk      ),
.rstn      (rstn     ),
.x_add_in  (x_add_in ),
.y_add_in  (y_add_in ),
.SC_singal (SC_singal),  // SC_singal = 1 ，2个SUB_DW数据并行；
.z_add_out (z_add_out)
);



// 执行减法，（A - B*Tw）mod M
assign x_sub_in = A_in_r4;  
assign y_sub_in = z_mul_out;



SC_mod_sub SC_mod_sub(
.clk       (clk       ),
.rstn      (rstn      ),
.x_sub_in  (x_sub_in  ),
.y_sub_in  (y_sub_in  ),
.SC_singal (SC_singal ),
.z_sub_out (z_sub_out )
);

assign a_out = z_add_out;
assign b_out = z_sub_out;

endmodule







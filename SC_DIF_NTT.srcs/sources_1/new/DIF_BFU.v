`timescale 1ns /1ns
`include "Four_step_NTT_parameter.vh"



///*
//VERSION 2   5 cycles

//Date     : 2023/07/09
//Author   : SL
//Function : 
//1. 蝶形单元采用按时域抽取的方式构�?�，即DIF_BFU
    
//    Out_1 = (a + b) mod P
//    Out_2 = (a - b)*w mod P
////one mod mul +one mod add +one mod sub
//mod mul is Sequential Logic,need clock
//mod add and mod sub are Combinational Logic ,no need clock



module DIF_BFU(
input wire clk,
input wire rstn,
input  wire SC_singal        ,
input wire [`DW-1:0]  a_in ,   // 上支输入
input wire [`DW-1:0]  b_in ,   // 下支输入
input wire [`DW-1:0]  Tw_in,   // 旋转因子
output reg [`DW-1:0]  a_out,
//output reg [`DW-1:0]  b_out
output wire [`DW-1:0]  b_out

);

//reg  [`DW-1:0]  A_in_r, A_in_r1, A_in_r2, A_in_r3, A_in_r4;
reg  [`DW-1:0]  A_in_r;
reg  [`DW-1:0]  B_in_r, Tw_in_r,Tw_in_r1;
wire [`DW-1:0]  x_mul_in,  y_mul_in;
wire [`DW-1:0]  x_add_in,  y_add_in;
wire [`DW-1:0]  x_sub_in,  y_sub_in;
wire [`DW-1:0]  z_add_out, z_sub_out,z_mul_out;


//regester the input for one stage ,because b*w,so regester a for more stage
always@(posedge clk or negedge rstn)
begin
  if(!rstn) 
    begin
	  A_in_r   <= 0;
//	  A_in_r1  <= 0;
//	  A_in_r2  <= 0;
//	  A_in_r3  <= 0;	
//	  A_in_r4  <= 0;	  
	  B_in_r   <= 0;	  
	  Tw_in_r  <= 0;	
	    Tw_in_r1  <= 0;	
//	  a_out    <= 0;	
//	  b_out    <= 0;	  
    end
  else
    begin
	  A_in_r    <= a_in;//no regester  a_in 
//	  A_in_r1   <= A_in_r;//regester  a_in  for 1 stages
//	  A_in_r2   <= A_in_r1;
//	  A_in_r3   <= A_in_r2;	
//	  A_in_r4   <= A_in_r3;		  
	  B_in_r    <= b_in;
	  Tw_in_r   <= Tw_in;
	  Tw_in_r1<= Tw_in_r;
//	  a_out     <= z_add_out;	
//	  b_out     <= z_mul_out;	 	  
	end
end




//// 先执行乘法，把旋转因子乘以B
//assign x_mul_in = B_in_r;
//assign y_mul_in = Tw_in_r;
////one mod mul 
//mod_mul mod_mul(
//.clk       (clk      ),
//.rstn      (rstn     ),
//.x_mul_in  (x_mul_in ),
//.y_mul_in  (y_mul_in ),
//.z_mul_out (z_mul_out)
//);

// 执行加法，（A + B）mod M
assign x_add_in = A_in_r;  //�?3拍，保证加减法的两个输入同时到，分析波形时直观一�?
assign y_add_in = B_in_r;

//one mod add
//mod_add  mod_add(
//.x_add_in  (x_add_in ),
//.y_add_in  (y_add_in ),
//.z_add_out (z_add_out)
//);

SC_mod_add SC_mod_add(
.clk       (clk      ),
.rstn      (rstn     ),
.x_add_in  (x_add_in ),
.y_add_in  (y_add_in ),
.SC_singal (SC_singal),  // SC_singal = 1 ��2��SUB_DW���ݲ��У�
.z_add_out (z_add_out)
);

reg  [`DW-1:0] z_add_out_r,z_add_out_r1,z_add_out_r2,z_add_out_r3,z_add_out_r4;
reg [`DW-1:0] z_sub_out_r;

always@(posedge clk or negedge rstn)
begin
  if(!rstn) 
    begin
	  z_add_out_r   <= 0;
	  z_add_out_r1  <= 0;
	  z_add_out_r2  <= 0;
	  z_add_out_r3  <= 0;	
	  z_add_out_r4  <= 0;	  
	  
	  z_sub_out_r<=0;
	   a_out     <=0;
	
    end
  else
    begin
	       z_add_out_r   <= z_add_out;//no regester  a_in 
	  	  z_add_out_r1  <=  z_add_out_r;//regester  a_in  for 1 stages
	  	  z_add_out_r2  <=  z_add_out_r1;
	  	  z_add_out_r3  <=  z_add_out_r2;	
	  	  z_add_out_r4  <= z_add_out_r3;	

	  	  a_out     <= z_add_out_r2;	
	  	  z_sub_out_r<= z_sub_out;
	  	 	  
	end
end


// 执行减法，（(A - B)*W）mod M
assign x_sub_in = A_in_r;  
assign y_sub_in = B_in_r;

//one mod sub
//mod_sub  mod_sub(
//.x_sub_in (x_sub_in ),
//.y_sub_in (y_sub_in ),
//.z_sub_out(z_sub_out)
//);

SC_mod_sub SC_mod_sub(
.clk       (clk       ),
.rstn      (rstn      ),
.x_sub_in  (x_sub_in  ),
.y_sub_in  (y_sub_in  ),
.SC_singal (SC_singal ),
.z_sub_out (z_sub_out )
);

// 先执行乘法，把旋转因子乘以B
assign x_mul_in = z_sub_out;
assign y_mul_in = Tw_in_r1;
//one mod mul 
//karatsuba64_modmul karatsuba64_modmul(
//.clk       (clk      ),
//.rstn      (rstn     ),
//.x_mul_in  (x_mul_in ),
//.y_mul_in  (y_mul_in ),
//.z_mul_out (z_mul_out)
//);
SC_mod_mul SC_mod_mul(
.clk       (clk       ),
.rstn      (rstn      ),
.x_mul_in  (x_mul_in  ),
.y_mul_in  (y_mul_in  ),
.SC_singal (SC_singal ),  // SC_singal = 1 ��2��SUB_DW���ݲ��У�
.z_mul_out (z_mul_out )
);
assign   b_out     = z_mul_out;	 	 
endmodule



//*/



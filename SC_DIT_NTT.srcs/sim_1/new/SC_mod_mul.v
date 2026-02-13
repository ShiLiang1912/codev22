`timescale 1ns / 1ps
`include "Four_step_NTT_parameter.vh"



module SC_mod_mul #(
    parameter DATA_WIDTH = 64
)(
    input  wire           clk       ,
    input  wire           rstn      ,
    input  wire [`DW-1:0] x_mul_in  ,
    input  wire [`DW-1:0] y_mul_in  ,
    input  wire           SC_singal ,  // SC_singal = 1 ，2个SUB_DW数据并行；
    output reg  [`DW-1:0] z_mul_out

);

    
    //localparam M1  = `M; // 模数
    //localparam u1  = `u; // 预计算值
    
    
    //localparam SUB_M_H  = `SUB_M1_H; // 模数
    //localparam SUB_u_H  = `SUB_u1_H; // 预计算值
    //localparam SUB_M_L  = `SUB_M1_L; // 模数
    //localparam SUB_u_L  = `SUB_u1_L; // 预计算值

    localparam [63:0] M1 = `M;
    localparam [63:0] u1 = `u;

    localparam [31:0] SUB_M_H  = `SUB_M1_H; // 模数
    localparam [31:0] SUB_u_H  = `SUB_u1_H; // 预计算值
    localparam [31:0] SUB_M_L  = `SUB_M1_L; // 模数
    localparam [31:0] SUB_u_L  = `SUB_u1_L; // 预计算值
    //wire [`SUB_DW-1:0] db_z_mul_out_H, db_z_mul_out_L;
    
    
    //assign db_z_mul_out_H = z_mul_out[`DW-1 : `SUB_DW];
    //assign db_z_mul_out_L = z_mul_out[`SUB_DW-1 : 0  ];


    wire [`SUB_DW-1:0] x_mul_in_H, x_mul_in_L;
    wire [`SUB_DW-1:0] y_mul_in_H, y_mul_in_L;
    
    
    assign x_mul_in_L = x_mul_in[`SUB_DW-1 : 0      ];
//    assign x_mul_in_H = x_mul_in[`DW-1     : `SUB_DW];
    
    generate
    if (`SUB_DW < `DW) begin : GEN_X_MUL_IN_H
        assign x_mul_in_H = x_mul_in[`DW-1:`SUB_DW];
    end else begin : GEN_X_ADD_IN_H_ZERO
        assign x_mul_in_H = {(`DW-`SUB_DW){1'b0}}; // 当 SUB_DW==DW => 宽度为0，工具一般也能接受
    end
    endgenerate  
        
    assign y_mul_in_L = y_mul_in[`SUB_DW-1 : 0      ];
//    assign y_mul_in_H = y_mul_in[`DW-1     : `SUB_DW];
    
    generate
    if (`SUB_DW < `DW) begin : GEN_Y_MUL_IN_H
        assign y_mul_in_H = y_mul_in[`DW-1:`SUB_DW];
    end else begin : GEN_Y_ADD_IN_H_ZERO
        assign y_mul_in_H = {(`DW-`SUB_DW){1'b0}}; // 当 SUB_DW==DW => 宽度为0，工具一般也能接受
    end
    endgenerate      
    
    wire [31:0] x_mul_in_H_ext, x_mul_in_L_ext;
    wire [31:0] y_mul_in_H_ext, y_mul_in_L_ext;

    assign x_mul_in_H_ext = { {(32-`SUB_DW){1'b0}}, x_mul_in_L };
    assign x_mul_in_L_ext = { {(32-`SUB_DW){1'b0}}, x_mul_in_H };
    
    assign y_mul_in_H_ext = { {(32-`SUB_DW){1'b0}}, y_mul_in_L };
    assign y_mul_in_L_ext = { {(32-`SUB_DW){1'b0}}, y_mul_in_H };

    reg  [63:0] Z_r1_L        , Z_r1_H         ; 
    reg  [63:0] Z_r2_L        , Z_r2_H         ;
    reg  [63:0] Z_r3_L        , Z_r3_H         ;
    always@(posedge clk or negedge rstn)
    begin
      if(!rstn) 
        begin
          Z_r1_L    <= 0;   
          Z_r2_L    <= 0;   
          Z_r3_L    <= 0;	
          Z_r1_H  <= 0; 
          Z_r2_H  <= 0;
          Z_r3_H  <= 0;
    
        end
      else
        begin // 这两个乘法器是要复用的
          Z_r1_L    <= x_mul_in_L * y_mul_in_L;    
          Z_r2_L    <= Z_r1_L;                   
          Z_r3_L    <= Z_r2_L;
          Z_r1_H <= x_mul_in_H * y_mul_in_H;
          Z_r2_H <= Z_r1_H;                   
          Z_r3_H <= Z_r2_H;
    
        end
    end

    reg [65:0] temp_H_L;
    wire [65:0] temp_middle_ext;
    wire [64:0] temp_middle;
    
    always@(posedge clk or negedge rstn)
    begin
      if(!rstn) 
        begin
          temp_H_L  <= 0;  
        end
      else
        begin 
          temp_H_L  <= (x_mul_in_H+x_mul_in_L) * (y_mul_in_H+y_mul_in_L);   
        end
    end
    
    assign temp_middle_ext = temp_H_L-Z_r1_H-Z_r1_L;
    assign temp_middle =temp_middle_ext[64:0];

    wire [`SUB_DW*2-1:0]Z_r1_H_trunc,Z_r1_L_trunc;
    wire [`SUB_DW*2:0] temp_middle_trunc;
    
    assign Z_r1_H_trunc=Z_r1_H[`SUB_DW*2-1:0];
    assign temp_middle_trunc=temp_middle[`SUB_DW*2:0];
    assign Z_r1_L_trunc=Z_r1_L[`SUB_DW*2-1:0];
    
    wire [`DW*2-1:0] t_H,t_M,t_L;
    wire  [`DW*2-1:0] Z_r1_all        ;  
    reg   [`DW*2-1:0] Z_r2_all        ;
    reg   [`DW*2-1:0] Z_r3_all        ;
    //assign t_H = {Z_r1_H,{`DW{1'b0}}};
    
    assign t_H = {Z_r1_H_trunc,{`SUB_DW2{1'b0}}};
    assign t_M = {temp_middle_trunc,{`SUB_DW{1'b0}} };
    assign t_L = {Z_r1_L_trunc};

    assign Z_r1_all    = t_H + t_M  + t_L;
    always@(posedge clk or negedge rstn)
    begin
      if(!rstn) 
        begin
          Z_r2_all  <= 0;
          Z_r3_all  <= 0;
        end
      else
        begin 
          Z_r2_all  <= Z_r1_all;
          Z_r3_all  <= Z_r2_all;	
        end
    end

    wire  [`DW :0] z_shift_all     ;
    wire [`SUB_DW :0] z_shift_L     , z_shift_H      ;
    assign z_shift_all = Z_r1_all >> (`DW - 1);  
    assign z_shift_H   = Z_r1_H   >> (`SUB_DW - 1);     
    assign z_shift_L   = Z_r1_L   >> (`SUB_DW - 1);     


    reg  [`SUB_DW*2  :0] mul2_r_L      , mul2_r_H       ; 
    reg   [`DW*2  :0] mul2_r_all      ; 
    always@(posedge clk or negedge rstn)
    begin
      if(!rstn) 
        begin
          mul2_r_H   <= 0;
          mul2_r_L   <= 0;
          mul2_r_all <= 0;
        end
      else if(SC_singal == 1)
        begin
          mul2_r_H <= z_shift_H * SUB_u_H;
          mul2_r_L <= z_shift_L * SUB_u_L;	  
          mul2_r_all <= mul2_r_all;  
        end
      else if(SC_singal == 0)
        begin
          mul2_r_H   <= mul2_r_H ;
          mul2_r_L   <= mul2_r_L ;		
          mul2_r_all <= z_shift_all * u1;  
        end
    end

    wire  [`DW-1  :0] mul2_shift_all  ;
    wire [`SUB_DW-1  :0] mul2_shift_L  , mul2_shift_H   ;
    
    assign mul2_shift_all = mul2_r_all >> (`DW + 1); 
    assign mul2_shift_H   = mul2_r_H >> (`SUB_DW + 1); 
    assign mul2_shift_L   = mul2_r_L >> (`SUB_DW + 1); 

    reg  [`SUB_DW*2-1:0] mul3_r_L      , mul3_r_H       ;
    reg   [`DW*2-1:0] mul3_r_all      ;
    
    always @(posedge clk or negedge rstn) begin
      if (!rstn) begin
        mul3_r_H   <= 'd0;
        mul3_r_L   <= 'd0;
        mul3_r_all <= 'd0;
      end else begin
        // H/L 两路无论 SC_singal 为 0/1 都更新（逻辑相同，合并）
        mul3_r_H <= mul2_shift_H * SUB_M_H;
        mul3_r_L <= mul2_shift_L * SUB_M_L;
    
        // all 只在 SC_singal==0 时更新；SC_singal==1 时保持
        if (SC_singal == 1'b0)
          mul3_r_all <= mul2_shift_all * M1;
        else
          mul3_r_all <= mul3_r_all;   // 可写可不写（见下方说明）
      end
    end
    
    wire [`SUB_DW*2-1:0] sub_L         , sub_H          ;
    wire [`SUB_DW    :0] sub_low_L     , sub_low_H      ;
    wire [`SUB_DW-1  :0] sub_correct_L , sub_correct_H  ;
    wire [`SUB_DW-1  :0] P_d_L         , P_d_H          ;
    wire                 sign_L        , sign_H         ;
    
    
    assign sub_H                = Z_r3_H - mul3_r_H;
    assign sub_low_H            = sub_H[`SUB_DW : 0];
    assign {sign_H,sub_correct_H} = sub_low_H - SUB_M_H;
    assign P_d_H                = (sign_H == 1) ? sub_low_H : sub_correct_H;
    
    
    assign sub_L                = Z_r3_L - mul3_r_L;
    assign sub_low_L            = sub_L[`SUB_DW : 0];
    assign {sign_L,sub_correct_L} = sub_low_L - SUB_M_L;
    assign P_d_L                = (sign_L == 1) ? sub_low_L : sub_correct_L;
    
    wire  [`DW*2-1:0] sub_all         ;
    wire  [`DW    :0] sub_low_all     ;
    wire  [`DW-1  :0] sub_correct_all ;
    wire  [`DW-1  :0] P_d_all         ;
    wire              sign_all        ;
    assign sub_all                    = Z_r3_all - mul3_r_all;
    assign sub_low_all                = sub_all[`DW : 0];
    assign {sign_all,sub_correct_all} = sub_low_all - M1;
    assign P_d_all                    = (sign_all == 1) ? sub_low_all : sub_correct_all;
    
    
    
    always@(posedge clk or negedge rstn)
    begin
      if(!rstn) 
        z_mul_out <= 0;
      else  if(SC_singal == 1)
        z_mul_out <= {P_d_H, P_d_L};  // 这两个结果是需要复用的
      else if(SC_singal == 0)
        z_mul_out <= P_d_all  ;
    end



endmodule

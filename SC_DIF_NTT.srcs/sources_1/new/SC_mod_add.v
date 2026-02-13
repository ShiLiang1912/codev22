`timescale 1ns / 1ps
`include "Four_step_NTT_parameter.vh"



module SC_mod_add(
    input  wire           clk       ,
    input  wire           rstn      ,
    input  wire [`DW-1:0] x_add_in  ,
    input  wire [`DW-1:0] y_add_in  ,
    input  wire           SC_singal ,  // SC_singal = 1 ，2个SUB_DW数据并行；
    output reg [`DW-1:0]  z_add_out
);


    //wire [`SUB_DW-1:0] db_z_add_out_H, db_z_add_out_L;
    
    //assign db_z_add_out_H = z_add_out[`DW-1 : `SUB_DW];
    //assign db_z_add_out_L = z_add_out[`SUB_DW-1 : 0  ];
    
    wire [`SUB_DW-1:0] x_add_in_H, x_add_in_L;
    wire [`SUB_DW-1:0] y_add_in_H, y_add_in_L;
    
    assign x_add_in_L = x_add_in[`SUB_DW-1 : 0      ];
//    assign x_add_in_H = x_add_in[`DW-1     : `SUB_DW];
    generate
    if (`SUB_DW < `DW) begin : GEN_X_ADD_IN_H
        assign x_add_in_H = x_add_in[`DW-1:`SUB_DW];
    end else begin : GEN_X_ADD_IN_H_ZERO
        assign x_add_in_H = {(`DW-`SUB_DW){1'b0}}; // 当 SUB_DW==DW => 宽度为0，工具一般也能接受
    end
    endgenerate   
    
     
    assign y_add_in_L = y_add_in[`SUB_DW-1 : 0      ];
    
//    assign y_add_in_H = y_add_in[`DW-1     : `SUB_DW];
    generate
    if (`SUB_DW < `DW) begin : GEN_Y_ADD_IN_H
        assign y_add_in_H = y_add_in[`DW-1:`SUB_DW];
    end else begin : GEN_Y_ADD_IN_H_ZERO
        assign y_add_in_H = {(`DW-`SUB_DW){1'b0}}; // 当 SUB_DW==DW => 宽度为0，工具一般也能接受
    end
    endgenerate      
    
    wire [31:0] x_add_in_H_ext, x_add_in_L_ext;
    wire [31:0] y_add_in_H_ext, y_add_in_L_ext;

    assign x_add_in_L_ext = { {(32-`SUB_DW){1'b0}}, x_add_in_L };
    assign x_add_in_H_ext = { {(32-`SUB_DW){1'b0}}, x_add_in_H };
    
    assign y_add_in_L_ext = { {(32-`SUB_DW){1'b0}}, y_add_in_L };
    assign y_add_in_H_ext = { {(32-`SUB_DW){1'b0}}, y_add_in_H };

    wire [32 : 0] sum_H_ext; 
    wire [32 : 0] sum_L_ext;
    
    assign  sum_H_ext    = x_add_in_H_ext + y_add_in_H_ext;
    assign  sum_L_ext    = x_add_in_L_ext + y_add_in_L_ext;


    wire [`SUB_DW : 0] sum_H; 
    wire [`SUB_DW : 0] sum_L;
    wire [`DW     : 0] sum_all;
    
    assign  sum_H    = sum_H_ext[`SUB_DW : 0];
    assign  sum_L    = sum_L_ext[`SUB_DW : 0];
    
    assign  sum_all  = (sum_L[`SUB_DW] == 0) ? {sum_H,sum_L[`SUB_DW-1:0]} : {sum_H + 1, sum_L[`SUB_DW-1:0]};
    
    wire [`SUB_DW : 0] tmp_H;
    wire [`SUB_DW : 0] tmp_L;
    wire [`DW     : 0] tmp_all;
    
    assign  tmp_H    = sum_H     - `SUB_M;
    assign  tmp_L    = sum_L     - `SUB_M;	 
    assign  tmp_all  = sum_all   - `M;
    
    wire sel_H  ;
    wire sel_L  ;
    wire sel_all;
    
    assign sel_H   = ( (sum_H[`SUB_DW] == 0) && (tmp_H[`SUB_DW] == 1) ) ?  0 : 1;
    assign sel_L   = ( (sum_L[`SUB_DW] == 0) && (tmp_L[`SUB_DW] == 1) ) ?  0 : 1;
    assign sel_all = ( (sum_all[`DW] == 0)   && (tmp_all[`DW] == 1)   ) ?  0 : 1;
    
    
    always@(posedge clk or negedge rstn)
    begin
      if(!rstn) 
        z_add_out  <= 0;
      else if((SC_singal == 1) && (sel_H == 1) && (sel_L == 1))
        z_add_out  <= {tmp_H[`SUB_DW-1:0], tmp_L[`SUB_DW-1:0]};
      else if((SC_singal == 1) && (sel_H == 1) && (sel_L == 0))
        z_add_out  <= {tmp_H[`SUB_DW-1:0], sum_L[`SUB_DW-1:0]};	
      else if((SC_singal == 1) && (sel_H == 0) && (sel_L == 1))
        z_add_out  <= {sum_H[`SUB_DW-1:0], tmp_L[`SUB_DW-1:0]};	
      else if((SC_singal == 1) && (sel_H == 0) && (sel_L == 0))
        z_add_out  <= {sum_H[`SUB_DW-1:0], sum_L[`SUB_DW-1:0]};	
      else if((SC_singal == 0) && (sel_all == 1))
        z_add_out <= tmp_all[`DW-1:0];
      else if((SC_singal == 0) && (sel_all == 0))
        z_add_out <= sum_all[`DW-1:0];
      else 
        z_add_out <= z_add_out;
    end



endmodule

`timescale 1ns / 1ps
`include "Four_step_NTT_parameter.vh"


module SC_mod_sub(
    input  wire           clk       ,
    input  wire           rstn      ,
    input  wire [`DW-1:0] x_sub_in  ,
    input  wire [`DW-1:0] y_sub_in  ,
    input  wire           SC_singal ,
    output reg [`DW-1:0]  z_sub_out
);



    //wire [`SUB_DW-1:0] db_z_sub_out_H, db_z_sub_out_L;
    
    //assign db_z_sub_out_H = z_sub_out[`DW-1 : `SUB_DW];
    //assign db_z_sub_out_L = z_sub_out[`SUB_DW-1 : 0  ];
    
    
    wire [`SUB_DW-1:0] x_sub_in_H, x_sub_in_L;
    wire [`SUB_DW-1:0] y_sub_in_H, y_sub_in_L;
    
    assign x_sub_in_L = x_sub_in[`SUB_DW-1 : 0      ];
//    assign x_sub_in_H = x_sub_in[`DW-1     : `SUB_DW];
    generate
    if (`SUB_DW < `DW) begin : GEN_X_SUB_IN_H
        assign x_sub_in_H = x_sub_in[`DW-1:`SUB_DW];
    end else begin : GEN_X_ADD_IN_H_ZERO
        assign x_sub_in_H = {(`DW-`SUB_DW){1'b0}}; // 当 SUB_DW==DW => 宽度为0，工具一般也能接受
    end
    endgenerate   
    
    assign y_sub_in_L = y_sub_in[`SUB_DW-1 : 0      ];
//    assign y_sub_in_H = y_sub_in[`DW-1     : `SUB_DW];
    generate
    if (`SUB_DW < `DW) begin : GEN_Y_SUB_IN_H
        assign y_sub_in_H = y_sub_in[`DW-1:`SUB_DW];
    end else begin : GEN_Y_SUB_IN_H_ZERO
        assign y_sub_in_H = {(`DW-`SUB_DW){1'b0}}; // 当 SUB_DW==DW => 宽度为0，工具一般也能接受
    end
    endgenerate   

    wire [31:0] x_sub_in_H_ext, x_sub_in_L_ext;
    wire [31:0] y_sub_in_H_ext, y_sub_in_L_ext;

    assign x_sub_in_L_ext = { {(32-`SUB_DW){1'b0}}, x_sub_in_L };
    assign x_sub_in_H_ext = { {(32-`SUB_DW){1'b0}}, x_sub_in_H };
    
    assign y_sub_in_L_ext = { {(32-`SUB_DW){1'b0}}, y_sub_in_L };
    assign y_sub_in_H_ext = { {(32-`SUB_DW){1'b0}}, y_sub_in_H };

    wire [32 : 0] sub_H_ext; 
    wire [32 : 0] sub_L_ext;
    
    assign  sub_H_ext    = x_sub_in_H_ext - y_sub_in_H_ext;
    assign  sub_L_ext    = x_sub_in_L_ext - y_sub_in_L_ext;


    wire [`SUB_DW : 0] sub_H; 
    wire [`SUB_DW : 0] sub_L;
    wire [`DW     : 0] sub_all;
    
    assign  sub_H    = sub_H_ext[`SUB_DW : 0];
    assign  sub_L    = sub_L_ext[`SUB_DW : 0];


    assign  sub_all  = (sub_L[`SUB_DW] == 0) ? {sub_H,sub_L[`SUB_DW-1:0]}: {sub_H - 1, sub_L[`SUB_DW-1:0]};
    
    wire [`SUB_DW : 0] tmp_H;
    wire [`SUB_DW : 0] tmp_L;
    wire [`DW : 0] tmp_all;
    
    assign tmp_H   = sub_H   + `SUB_M;	
    assign tmp_L   = sub_L   + `SUB_M;
    assign tmp_all = sub_all + `M    ;
    
    
    always@(posedge clk or negedge rstn)
    begin
      if(!rstn) 
        z_sub_out  <= 0;
      else if((SC_singal == 1) && (sub_H[`SUB_DW] == 1 ) && (sub_L[`SUB_DW] == 1 ))
        z_sub_out  <= {tmp_H[`SUB_DW-1:0], tmp_L[`SUB_DW-1:0]};
      else if((SC_singal == 1) && (sub_H[`SUB_DW] == 1 ) && (sub_L[`SUB_DW] == 0 ))
        z_sub_out  <= {tmp_H[`SUB_DW-1:0], sub_L[`SUB_DW-1:0]};
      else if((SC_singal == 1) && (sub_H[`SUB_DW] == 0 ) && (sub_L[`SUB_DW] == 1 ))
        z_sub_out  <= {sub_H[`SUB_DW-1:0], tmp_L[`SUB_DW-1:0]};
      else if((SC_singal == 1) && (sub_H[`SUB_DW] == 0 ) && (sub_L[`SUB_DW] == 0 ))
        z_sub_out  <= {sub_H[`SUB_DW-1:0], sub_L[`SUB_DW-1:0]};
      else if((SC_singal == 0) && (sub_all[`DW] == 1 ))
        z_sub_out  <= tmp_all[`DW-1:0];
      else if((SC_singal == 0) && (sub_all[`DW] == 0 ))
        z_sub_out  <= sub_all;	
      else 
        z_sub_out  <= z_sub_out;
    end
    




endmodule

`define DW 60         // 总的数据位宽
`define SUB_DW 30      // 下一级的位宽 ，功能仿真的时候用这个
`define SUB_DW2 60


`define M  30'd1073707009   // modulus
`define u  31'd1073776640   // 预计算值 

`define SUB_M  30'd1073707009   // modulus
`define SUB_u  31'd1073776640   // 预计算值 
`define sub_modular_half 536853505  // (M+1)/2

//随便给的一个值
`define  modular_half 536853505 

`define SUB_M1_H  30'd1073707009   
`define SUB_u1_H  31'd1073776640 
`define SUB_M1_L  30'd1073707009 
`define SUB_u1_L  31'd1073776640


`define M_half_L  15'b111100000000001  
`define M_half_H  15'b111111111111110 

`define u_half_L  16'b1000100000000000    
`define u_half_H  16'b0100000000000000  





`define depth   64
`define depth_32 32  
`define depth_64 64 



///////NTT
`define tw8_0    30'd1
`define tw8_1    30'd237983741
`define tw8_2    30'd756654039
`define tw8_3    30'd386577268



`define tw16_0     30'd1
`define tw16_1     30'd790395049
`define tw16_2     30'd237983741
`define tw16_3     30'd892179395
`define tw16_4     30'd756654039         
`define tw16_5     30'd159317188  
`define tw16_6     30'd386577268
`define tw16_7     30'd669101985


`define tw32_0    30'd1
`define tw32_1    30'd1012022445
`define tw32_2    30'd790395049
`define tw32_3    30'd559119767
`define tw32_4    30'd237983741
`define tw32_5    30'd781291768
`define tw32_6    30'd892179395
`define tw32_7    30'd763352303
`define tw32_8    30'd756654039
`define tw32_9    30'd614675591
`define tw32_10   30'd159317188
`define tw32_11   30'd274298051
`define tw32_12   30'd386577268
`define tw32_13   30'd289581939
`define tw32_14   30'd669101985
`define tw32_15   30'd998490190


`define tw64_0   30'd1
`define tw64_1   30'd1012883879
`define tw64_2   30'd1012022445
`define tw64_3   30'd295858674
`define tw64_4   30'd790395049
`define tw64_5   30'd681021836
`define tw64_6   30'd559119767
`define tw64_7   30'd451545390
`define tw64_8   30'd237983741
`define tw64_9   30'd893179956
`define tw64_10  30'd781291768
`define tw64_11  30'd420603237
`define tw64_12  30'd892179395
`define tw64_13  30'd319797578
`define tw64_14  30'd763352303
`define tw64_15  30'd484965608
`define tw64_16  30'd756654039
`define tw64_17  30'd332102950
`define tw64_18  30'd614675591
`define tw64_19  30'd779765305
`define tw64_20  30'd159317188
`define tw64_21  30'd286935263
`define tw64_22  30'd274298051
`define tw64_23  30'd426078781
`define tw64_24  30'd386577268
`define tw64_25  30'd863022901
`define tw64_26  30'd289581939
`define tw64_27  30'd974034532
`define tw64_28  30'd669101985
`define tw64_29  30'd801265300
`define tw64_30  30'd998490190
`define tw64_31  30'd671613676
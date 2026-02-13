def generate_verilog():
    input_path = "F:/Users/28162/Desktop/SL/test_data/4D_NTT_32_64_16_2/DATA_WIDTH_36/INTT/input/"
    output_path = "F:/Users/28162/Desktop/SL/test_data/4D_NTT_32_64_16_2/DATA_WIDTH_36/INTT/output_verify/"

    with open("gen_readmemh_input_output.v", "w") as f:
        # === 生成 input 部分 ===
        for para in range(1, 9):       # para01 ~ para16
            for idx in range(32):       # 00 ~ 63
                f.write(f'$readmemb("{input_path}input_para{para:02d}_{idx:02d}.txt", '
                        f'top_data_in_para{para:02d}_{idx:02d});\n')

        f.write("\n")

        # === 生成 output_verify 部分 ===
        for para in range(1, 257):       # para01 ~ para64
            for idx in range(2):       # 00 ~ 15
                f.write(f'$readmemb("{output_path}output_verify_para{para:03d}_{idx:01d}.txt", '
                        f'top_data_out_para{para:03d}_{idx:01d});\n')

if __name__ == "__main__":
    generate_verilog()

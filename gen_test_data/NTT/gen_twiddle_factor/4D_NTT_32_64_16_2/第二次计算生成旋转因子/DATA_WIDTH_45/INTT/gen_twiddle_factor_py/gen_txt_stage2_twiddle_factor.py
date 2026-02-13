def quick_power(a, b, mod):
    res = 1
    while b:
        if b & 1:
            res = (res * a) % mod
        a = (a * a) % mod
        b >>= 1
    return res

def int_to_bin_str(value, width):
    return format(value, f'0{width}b')

def generate_rotation_factors():
    N1, N2, N3 = 32, 64, 16
    p = 35184368025601
    g = 13
    Wn1 = quick_power(g, (p - 1) // (N1 * N2 * N3), p)
    Wn1_f1 = quick_power(Wn1, p - 2, p)
    Wn2 = quick_power(g, (p - 1) // (N2 * N3), p)
    Wn2_f1 = quick_power(Wn2, p - 2, p)

    # X / Y 方向旋转因子
    stage2_rom_tw_x = [quick_power(Wn1_f1, i, p) % p for i in range(N1)]
    stage2_rom_tw_y = [quick_power(Wn2_f1, j, p) % p for j in range(N2)]

    width = 45

    # ---------- stage2_rom_tw_x.txt ----------
    with open("stage2_rom_tw_x.txt", "w") as fx:
        fx.write("\n".join(int_to_bin_str(v, width) for v in stage2_rom_tw_x))

    # ---------- stage2_rom_tw_y.txt ----------
    concatenated_value = 0
    for v in stage2_rom_tw_y:
        concatenated_value = (concatenated_value << width) | v

    concat_width = width * len(stage2_rom_tw_y)
    zero_value = 0

    with open("stage2_rom_tw_y.txt", "w") as fy:
        fy.write(int_to_bin_str(concatenated_value, concat_width) + "\n")
        fy.write(int_to_bin_str(zero_value, concat_width))

    print(
        f"生成完成:\n"
        f"  stage2_rom_tw_x.txt  ({N1} 行 × {width}bit)\n"
        f"  stage2_rom_tw_y.txt  (2 行 × {concat_width}bit)"
    )

if __name__ == "__main__":
    generate_rotation_factors()

def quick_power(a, b, mod):
    res = 1
    while b:
        if b & 1:
            res = (res * a) % mod
        a = (a * a) % mod
        b >>= 1
    return res
# 扩展欧几里得
def egcd(a, b):
    if a == 0:
        return b, 0, 1
    g, x1, y1 = egcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return g, x, y

# 计算模逆
def modinv(a, mod):
    g, x, y = egcd(a, mod)
    if g != 1:
        raise ValueError("Modular inverse does not exist")
    return (x % mod + mod) % mod

def int_to_bin_str(value, width):
    """转成定宽二进制字符串"""
    return format(value, f'0{width}b')


def generate_rotation_factors():
    N1, N2, N3, N4 = 32, 64, 16, 2
    N = N1 * N2 * N3 * N4
    
    p = 35184368025601
    g = 13
    N_inv = modinv(N, p)
    # 基本旋转因子
    Wn1 = quick_power(g, (p - 1) // (N1 * N2 * N3 * N4), p)
    Wn1_f1 = quick_power(Wn1, p - 2, p)
    # N_inv = modinv(N, p)
    # Wn1_f1_div_N = (Wn1_f1 * N_inv) % p

    Wn2 = quick_power(g, (p - 1) // (N2 * N3 * N4), p)
    Wn2_f1 = quick_power(Wn2, p - 2, p)
    Wn3 = quick_power(g, (p - 1) // (N3 * N4), p)
    Wn3_f1 = quick_power(Wn3, p - 2, p)

    # X / Y / Z 方向旋转因子
    stage3_rom_tw_x = [quick_power(Wn1_f1, i, p) for i in range(N1)]
    
    # stage3_rom_tw_x = [
    #     (quick_power(Wn1_f1, i, p) * N_inv) % p
    #     for i in range(N1)
    # ]

    # print("Check:", (stage3_rom_tw_x[0] * N) % p)

    stage3_rom_tw_y = [quick_power(Wn2_f1, j, p) for j in range(N2)]
    stage3_rom_tw_z = [quick_power(Wn3_f1, k, p) for k in range(N3)]

    bit_width = 45

    # =========================================================
    # X 方向：一行一个 36bit
    # =========================================================
    with open("stage3_rom_tw_x.txt", "w") as f:
        f.write("\n".join(int_to_bin_str(v, bit_width) for v in stage3_rom_tw_x))

    # =========================================================
    # Y 方向：一行一个 36bit
    # =========================================================
    with open("stage3_rom_tw_y.txt", "w") as f:
        f.write("\n".join(int_to_bin_str(v, bit_width) for v in stage3_rom_tw_y))

    # =========================================================
    # Z 方向：16 个因子拼成 1 行（高位 → 低位）
    # =========================================================
    concat_val = 0
    for k in range(N3):
        concat_val = (concat_val << bit_width) | stage3_rom_tw_z[k]

    concat_str = format(concat_val, f"0{bit_width * N3}b")

    with open("stage3_rom_tw_z.txt", "w") as f:
        f.write(concat_str)

    print("TXT 文件生成完成：")
    print("  stage3_rom_tw_x.txt  (32 行 × 36bit)")
    print("  stage3_rom_tw_y.txt  (64 行 × 36bit)")
    print("  stage3_rom_tw_z.txt  (1 行 × 576bit)")


if __name__ == "__main__":
    generate_rotation_factors()

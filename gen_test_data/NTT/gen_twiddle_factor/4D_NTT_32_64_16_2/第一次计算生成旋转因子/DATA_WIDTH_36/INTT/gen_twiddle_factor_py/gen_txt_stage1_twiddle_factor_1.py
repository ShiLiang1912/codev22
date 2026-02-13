def quick_power(a, b, mod):
    res = 1
    while b > 0:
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
def main():
    N1, N2 = 32, 64
    p = 68718428161
    g = 7
    N=65536
    N_inv = modinv(N, p)
    # 基旋转因子
    Wn1 = quick_power(g, (p - 1) // (N1 * N2), p)
    Wn1_f1 = quick_power(Wn1, p - 2, p)

    psi=quick_power(g, (p - 1) // (2*N), p)
    psi_inv=quick_power(psi, p - 2, p)

    # 生成旋转因子
    rotation_factors = []
    # for j in range(N2):
    #     for k in [1, 2, 4, 8, 16]:
    #         val = quick_power(Wn1_f1, k * j, p)
    #         rotation_factors.append(format(val, '036b'))
    
    for j in range(N2):
        for k in [1, 2, 4, 8, 16]:
            val = quick_power(Wn1_f1, k * j, p)

            if k == 1:
                val = (val * N_inv) % p
            else:
                val = val % p

            rotation_factors.append(format(val, '036b'))

    # 每 5 个拼成一行（180bit）
    combined_32 = []
    for k in range(0, len(rotation_factors), 5):
        combined_32.append(''.join(rotation_factors[k:k+5]))

    # 这里只生成 1 个 TXT 文件（与你当前逻辑一致）
    txt_files = [[] for _ in range(1)]
    for idx, data in enumerate(combined_32):
        file_id = idx % 1
        txt_files[file_id].append(data)

    # 写 TXT 文件
    for file_idx, data_list in enumerate(txt_files, start=1):
        filename = f"stage1_twiddle_{file_idx:02d}.txt"
        with open(filename, "w") as f:
            f.write('\n'.join(data_list))

    print("TXT 文件生成完成")

if __name__ == "__main__":
    main()

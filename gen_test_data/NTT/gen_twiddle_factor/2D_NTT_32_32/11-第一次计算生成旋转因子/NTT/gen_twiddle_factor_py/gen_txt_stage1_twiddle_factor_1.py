def quick_power(a, b, mod):
    res = 1
    while b > 0:
        if b & 1:
            res = (res * a) % mod
        a = (a * a) % mod
        b >>= 1
    return res


def main():
    N1, N2 = 32, 32
    p = 1073707009
    g = 23

    # 计算基旋转因子
    Wn1 = quick_power(g, (p - 1) // (N1 * N2), p)

    # 生成旋转因子（5 个一组）
    rotation_factors = []
    for j in range(N2):
        for k in [1, 2, 4, 8, 16]:
            val = quick_power(Wn1, k * j, p) % p
            rotation_factors.append(format(val, '030b'))

    # 每 5 个拼成一行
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

import os
import random

def gen_rot_group(N):
    Nh = N // 2
    M = 2 * N
    rot_group = [0] * Nh
    five_pows = 1
    for i in range(Nh):
        rot_group[i] = five_pows
        five_pows = (five_pows * 5) % M
    return rot_group

def left_rotate(p, r, rot_group):
    N = len(p)
    M = 2 * N
    res = [0] * N
    pow_ = rot_group[r]
    for i in range(N):
        ipow = i * pow_
        shift = ipow % M
        if shift < N:
            res[shift] = p[i]
        else:
            res[shift - N] = -p[i]
    return res

def to_twos_complement(val, width):
    if val < 0:
        val = (1 << width) + val
    return format(val & ((1 << width) - 1), f'0{width}b')

if __name__ == "__main__":
    logN = 16
    N = 1 << logN          # 65536

    # ---------- 1. 生成边界输入多项式（只取 0 和 2^32-1），写入 poly_in.txt ----------
    DATA_WIDTH = 32
    MAX32 = (1 << 32) - 1

    # 只在 {0, MAX32} 中随机选择
    p = [0 if random.getrandbits(1) == 0 else MAX32 for _ in range(N)]
    # 等价写法：p = [random.choice([0, MAX32]) for _ in range(N)]

    with open("poly_in.txt", "w") as f_in:
        for val in p:
            f_in.write(to_twos_complement(val, DATA_WIDTH) + "\n")
    print("generated poly_in.txt")

    # ---------- 2. 执行自同构旋转 ----------
    rot_group = gen_rot_group(N)
    r = 3
    res = left_rotate(p, r, rot_group)

    # ---------- 3. 按原有规则生成输出验证文件 ----------
    T = 2
    Z = 16
    Y = 64
    BLOCK = T * Z * Y      # 2048
    NUM_POLY = 32
    assert BLOCK * NUM_POLY == N

    output_dir = "output_verify"
    os.makedirs(output_dir, exist_ok=True)

    file_contents = {}
    for t in range(T):
        for z in range(Z):
            for k in range(NUM_POLY):
                for group in range(8):
                    for y in range(group * 8, (group + 1) * 8):
                        para_index = (y % 8) + 1
                        filename = os.path.join(
                            output_dir, f"output_verify_para{para_index:02d}_{k:02d}.txt"
                        )
                        idx = t + (z << 1) + (y << 5) + k * BLOCK
                        bin_val = to_twos_complement(res[idx], DATA_WIDTH)

                        if filename not in file_contents:
                            file_contents[filename] = []
                        file_contents[filename].append(bin_val)

    for filename, lines in file_contents.items():
        with open(filename, "w") as f:
            f.write("\n".join(lines) + "\n")
        print(f"generated {filename}")

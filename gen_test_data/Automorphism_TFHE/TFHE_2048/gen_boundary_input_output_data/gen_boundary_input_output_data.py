import random

def polynomial_mul_by_xai(poly, a, N):
    res = [0] * N

    if a == 0:
        return poly.copy()
    elif a < N:
        for i in range(a):
            res[i] = -poly[i - a + N]
        for i in range(a, N):
            res[i] = poly[i - a]
    else:
        aa = a - N
        for i in range(aa):
            res[i] = poly[i - aa + N]
        for i in range(aa, N):
            res[i] = -poly[i - aa]

    return res

def to_twos_complement(val, width):
    """将有符号整数转为 width 位二进制补码字符串"""
    if val < 0:
        val = (1 << width) + val
    return format(val & ((1 << width) - 1), f'0{width}b')

# ================= 参数 =================
N = 2048
a = 2349
DATA_WIDTH = 64

# ---------- 1. 生成边界输入多项式（仅 0 和 2^64-1），写入 input_poly.txt ----------
MAXV = (1 << DATA_WIDTH) - 1
poly = [0 if random.getrandbits(1) == 0 else MAXV for _ in range(N)]
# 等价写法：poly = [random.choice([0, MAXV]) for _ in range(N)]

with open("input_poly.txt", "w") as f_in:
    for val in poly:
        f_in.write(to_twos_complement(val, DATA_WIDTH) + "\n")
print("generated input_poly.txt")

# ---------- 2. 计算多项式乘以 x^a ----------
Res_ram = polynomial_mul_by_xai(poly, a, N)

# ---------- 3. 生成 64 个输出序列 ----------
Res_outputs = [[] for _ in range(64)]
for Counter in range(32):
    for k in range(64):
        addr = Counter + 32 * k
        bin_val = to_twos_complement(Res_ram[addr], DATA_WIDTH)
        Res_outputs[k].append(bin_val)

# ---------- 4. 写入 Res_k.txt ----------
for k in range(64):
    filename = f"Res_{k}.txt"
    with open(filename, "w") as f:
        for value in Res_outputs[k]:
            f.write(value + "\n")
    print(f"generated {filename}")

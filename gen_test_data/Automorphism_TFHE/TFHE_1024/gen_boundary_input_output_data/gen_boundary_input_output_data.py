import os
import random

# ================= 多项式自同构 =================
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


# ================= 参数 =================
N = 1024
a = 452
DATA_WIDTH = 32
MAXV = (1 << DATA_WIDTH) - 1   # 2^32 - 1

# ---------- 1. 生成边界多项式（仅 0 或 2^32-1）----------
poly0 = [random.choice([0, MAXV]) for _ in range(N)]

# 等价更高效写法：
# poly0 = [0 if random.getrandbits(1)==0 else MAXV for _ in range(N)]


# ============== 整数转二进制补码 ==============
def to_twos_complement(val, width):
    if val < 0:
        val = (1 << width) + val
    return format(val & ((1 << width) - 1), f'0{width}b')


# ---------- 2. 写入输入多项式 poly_in.txt ----------
with open("input_poly.txt", "w") as f:
    for v in poly0:
        f.write(to_twos_complement(v, DATA_WIDTH) + "\n")

print("Generated poly_in.txt (boundary values only: 0 or 2^32-1)")


# ---------- 3. 自同构 ----------
Res_ram0 = polynomial_mul_by_xai(poly0, a, N)


# ---------- 4. 生成输出序列 ----------
Res_outputs = [[] for _ in range(64)]

for Counter in range(32):
    for k in range(32):
        addr = Counter + 32 * k
        Res_outputs[k].append(
            to_twos_complement(Res_ram0[addr], DATA_WIDTH)
        )


# ---------- 5. 输出到 output_verify ----------
output_dir = "output_verify"
os.makedirs(output_dir, exist_ok=True)

for k in range(64):
    filename = os.path.join(output_dir, f"Res_{k}.txt")
    with open(filename, "w") as f:
        for value in Res_outputs[k]:
            f.write(value + "\n")

print("Generated:")
print("  poly_in.txt")
print("  output_verify/Res_0.txt  ~ Res_31.txt  (each has 32 lines)")
print("  output_verify/Res_32.txt ~ Res_63.txt  (empty files)")

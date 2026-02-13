import os
import random
import math

# ================== 全局参数设置 ==================
# 设置随机种子以确保可复现性
random.seed(0)

# 模数和原根
#mod bit=36
# p = 68718428161  # 36位模数
# g = 7


#mod bit=45
p=35184368025601
g=13
# 维度参数
N1, N2, N3, N4 = 32, 64, 16, 2
N = N1 * N2 * N3 * N4

# ================== 辅助函数 ==================
def egcd(a, b):
    """扩展欧几里得算法"""
    if a == 0:
        return b, 0, 1
    g, x1, y1 = egcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return g, x, y

def modinv(a, mod):
    """计算模逆"""
    g, x, y = egcd(a, mod)
    if g != 1:
        raise ValueError("Modular inverse does not exist")
    return (x % mod + mod) % mod

def quick_power(a, b, mod):
    """快速幂算法"""
    res = 1
    while b:
        if b & 1:
            res = res * a % mod
        a = a * a % mod
        b >>= 1
    return res

def op21(a, p_val):
    """除以2取模运算"""
    if a % 2 == 0:
        return (a >> 1) % p_val
    else:
        return ((a >> 1) + ((p_val + 1) >> 1)) % p_val

def reverse_x(n, bit):
    """位反转"""
    h = 0
    for _ in range(bit):
        h = (h << 1) | (n & 1)
        n >>= 1
    return h

def bit_reversed(a):
    """位反转重排"""
    N = len(a)
    bit = int(math.log2(N))
    return [a[reverse_x(i, bit)] for i in range(N)]

# ================== INTT 核心函数 ==================
def DIF_INTT(x, N, Wn_f1, p_val):
    """频域抽取INTT"""
    s_max = int(math.log2(N))
    for s in range(s_max, 0, -1):
        m = 1 << s
        for j in range(m // 2):
            w = quick_power(Wn_f1, j * N // m, p_val)
            for k in range(N // m):
                idx1 = k * m + j
                idx2 = idx1 + m // 2
                t1 = x[idx1]
                t2 = x[idx2]
                x[idx1] = op21(t1 + t2, p_val) % p_val
                diff = (t1 - t2 + p_val) % p_val
                prod = diff * w % p_val
                x[idx2] = op21(prod, p_val)
    return x

# ================== 文件操作函数 ==================
def generate_random_4d_array():
    """生成随机的4D数组"""
    print("正在生成随机4D数组...")
    four_d_array = [[[[random.randint(0, p-1) for z in range(N4)] 
                      for k in range(N3)] 
                      for j in range(N2)] 
                      for i in range(N1)]
    return four_d_array
def generate_boundary_4d_array():
    """生成只包含 0 和 p-1 的4D数组（边界激励）"""
    print("正在生成边界4D数组（0 和 p-1）...")

    four_d_array = [[[[0 if random.getrandbits(1) == 0 else p-1
                        for z in range(N4)]
                        for k in range(N3)]
                        for j in range(N2)]
                        for i in range(N1)]

    return four_d_array
def write_input_files(four_d_array):
    """将输入数据写入文件（按照4D-NTT格式，并行度2）"""
    bit_width = 45  # 数据位宽
    output_dir = "input"
    os.makedirs(output_dir, exist_ok=True)
    
    print("正在写入输入文件（4D-NTT格式，并行度2）...")
    
    # 清空现有文件（如果存在）
    for filename in os.listdir(output_dir):
        if filename.startswith("input_para"):
            os.remove(os.path.join(output_dir, filename))
    
    # 用字典缓存所有文件的内容
    file_contents = {}
    
    # 并行度2：将64个j分为2组，每组32个j
    # 对于每个z,k,i,group,j
    for z in range(N4):
        for k in range(N3):
            for i in range(N1):
                for group in range(2):  # 改为2组
                    for j in range(group*32, (group+1)*32):  # 每组32个j
                        para_index = (j % 2) + 1  # 并行度索引1-2
                        filename = os.path.join(output_dir, f"input_para{para_index:02d}_{i:02d}.txt")
                        value = four_d_array[i][j][k][z]
                        # 使用二进制格式
                        bin_str = format(value, f'0{bit_width}b')
                        
                        if filename not in file_contents:
                            file_contents[filename] = []
                        file_contents[filename].append(bin_str)
    
    # 一次性写入所有文件
    for filename, lines in file_contents.items():
        with open(filename, "w") as f:
            f.write("\n".join(lines) + "\n")
    
    print(f"✅ 随机输入数据已保存到 {output_dir} 文件夹")
    


def read_input_files():
    """从input文件夹读取4D输入数据（并行度2）"""
    input_dir = "input"
    
    # 检查是否存在input文件夹
    if not os.path.exists(input_dir):
        print(f"❌ 错误：找不到 {input_dir} 文件夹")
        return None
    
    print("正在读取输入文件（4D-NTT格式，并行度2）...")
    
    # 初始化4D数组
    four_d_array = [[[[0 for z in range(N4)] 
                      for k in range(N3)] 
                      for j in range(N2)] 
                      for i in range(N1)]
    
    # 先读取所有文件内容
    file_data = {}
    for para_index in range(1, 3):  # 1-2
        for i in range(N1):  # 0-31
            filename = os.path.join(input_dir, f"input_para{para_index:02d}_{i:02d}.txt")
            
            if not os.path.exists(filename):
                print(f"❌ 错误：找不到文件 {filename}")
                return None
            
            try:
                with open(filename, "r") as f:
                    lines = [line.strip() for line in f.readlines()]
                    file_data[(para_index, i)] = lines
            except Exception as e:
                print(f"❌ 读取文件 {filename} 时出错: {e}")
                return None
    
    # 根据并行度2的规则解析数据
    # 对于每个z,k,i,group,j
    for z in range(N4):
        for k in range(N3):
            for i in range(N1):
                for group in range(2):  # 2组
                    for j in range(group*32, (group+1)*32):  # 每组32个j
                        para_index = (j % 2) + 1
                        filename_key = (para_index, i)
                        
                        if filename_key in file_data:
                            # 计算在文件中的位置
                            # 文件中的行顺序：先按z，再按k，再按group中的位置
                            # 每个文件有 N4 * N3 * 32 行
                            line_idx = z * (N3 * 32) + k * 32 + (j % 32)
                            
                            if line_idx < len(file_data[filename_key]):
                                bin_str = file_data[filename_key][line_idx]
                                value = int(bin_str, 2)
                                four_d_array[i][j][k][z] = value
                            else:
                                print(f"⚠️ 警告：文件 {filename_key} 的行数不足")
                        else:
                            print(f"⚠️ 警告：找不到文件索引 {filename_key}")
    
    print(f"✅ 成功读取4D输入数据")
    return four_d_array

# def save_output_files(four_d_array):
#     """将输出数据保存到文件（按照4D-NTT格式，并行度2）"""
#     output_dir = "output_verify"
#     os.makedirs(output_dir, exist_ok=True)
    
#     print("正在写入输出文件（4D-NTT格式，并行度2）...")
    
#     # 清空现有文件（如果存在）
#     for filename in os.listdir(output_dir):
#         if filename.startswith("output_verify_para"):
#             os.remove(os.path.join(output_dir, filename))
    
#     bit_width = 36  # 数据位宽
    
#     # 并行度2的输出文件组织方式：
#     # 文件名格式：output_verify_para{(N3*j//2 + k//2 + 1):03d}_{z}.txt
#     # 每个文件包含32*4=128行数据
#     for z in range(N4):  # z = 0,1
#         # j分为两组：0-31和32-63
#         for group in range(2):  # 2组
#             for j_base in range(16):  # 每组16个j
#                 j = group * 32 + j_base
#                 for k_base in range(8):  # 每组8个k
#                     k = group * 8 + k_base
                    
#                     # 计算文件名索引
#                     para_index = (j_base * 8 + k_base) + 1
#                     filename = os.path.join(output_dir, f"output_verify_para{para_index:03d}_{z}.txt")
                    
#                     with open(filename, "w") as f:
#                         # 每个文件写入N1*4行
#                         for i in range(N1):
#                             # j
#                             value = four_d_array[i][j][k][z]
#                             bin_str = format(value, f'0{bit_width}b')
#                             f.write(f"{bin_str}\n")
                            
#                             # j+16
#                             value = four_d_array[i][j+16][k][z]
#                             bin_str = format(value, f'0{bit_width}b')
#                             f.write(f"{bin_str}\n")
                            
#                             # j+32
#                             value = four_d_array[i][(j+32) % N2][k][z]
#                             bin_str = format(value, f'0{bit_width}b')
#                             f.write(f"{bin_str}\n")
                            
#                             # j+48
#                             value = four_d_array[i][(j+48) % N2][k][z]
#                             bin_str = format(value, f'0{bit_width}b')
#                             f.write(f"{bin_str}\n")
    
#     print(f"✅ 4D-NTT输出结果已保存到 {output_dir} 文件夹")
    
#     # 同时保存原始数值用于验证
#     with open("output_4d_values.txt", "w") as f:
#         f.write("4D-NTT输出数据（显示前2x2x2x2）:\n")
#         for i in range(min(2, N1)):
#             for j in range(min(2, N2)):
#                 for k in range(min(2, N3)):
#                     for z in range(min(2, N4)):
#                         f.write(f"  [{i}][{j}][{k}][{z}] = {four_d_array[i][j][k][z]}\n")
#     print("✅ 4D输出样本数据已保存到 output_4d_values.txt")


def save_output_files(four_d_array):
    N1, N2, N3, N4 = 32, 64, 16, 2
    output_dir = "output_verify"
    os.makedirs(output_dir, exist_ok=True)

    bit_width = 45  # 数据位宽

    # 遍历每个并行单元 (N2 * N3 * N4 = 64 * 8 * 2 = 1024)
    # 但我们希望输出 512 文件（每个文件对应 2 个 N4？还是 1个N4？）
    # 这里我假定每个 (j,k,z) 一个文件 → 一共 64*8*2 = 1024 文件
    # 如果要 512 文件，可考虑 z 维度合并写入（见下方注释）

    # for z in range(N4):      # z = 0,1
    #     for k in range(N3):  # k = 0~7
    #         for j in range(N2):  # j = 0~63
    #             # filename = os.path.join(output_dir, f"output_verify_para{j+1:02d}_{k:02d}_{z}.txt")
    #             filename = os.path.join(output_dir, f"output_verify_para{(k+N3*j):03d}_{z}.txt")
    #             with open(filename, "w") as f:
    #                 for i in range(N1):  # i = 0~63
    #                     value = four_d_array[i][j][k][z]
    #                     bin_str = format(value, f'0{bit_width}b')
    #                     f.write(f"{bin_str}\n")

    # print(f"4D 数据已保存到 {output_dir} 文件夹")




    
    for j in range(4):  # j = 0~63
        for k in range(N3):  # k = 0~7
            for z in range(N4):      # z = 0,1
                # filename = os.path.join(output_dir, f"output_verify_para{j+1:02d}_{k:02d}_{z}.txt")
                filename = os.path.join(output_dir, f"output_verify_para{(N3*j+k+1):03d}_{z}.txt")
                with open(filename, "w") as f:
                    for i in range(N1):  # i = 0~63
                        value = four_d_array[i][j][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+4][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+8][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+12][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+16][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+20][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+24][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+28][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+32][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+36][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+40][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+44][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+48][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+52][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+56][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

                        value = four_d_array[i][j+60][k][z]
                        bin_str = format(value, f'0{bit_width}b')
                        f.write(f"{bin_str}\n")

    print(f"4D 数据已保存到 {output_dir} 文件夹")

# ================== 4D-INTT 计算函数 ==================
def perform_4d_intt(four_d_array):
    """执行4D-INTT计算"""
    print("正在执行4D-INTT计算...")
    
    # 计算N的逆元
    N_inv = modinv(N, p)
    print(f"N的逆元 N_inv = {N_inv}")
    
    # ========== Stage 1：第 1 维 INTT ==========
    print("  步骤1: 第一维INTT (N1=32)...")
    s_max = int(math.log2(N1))
    Wn = quick_power(g, (p - 1)//N1, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    # 将4D数组转换为2D数组进行INTT
    two_d_array = [[four_d_array[i][j][k][z]
                    for i in range(N1)]
                   for z in range(N4)
                   for k in range(N3)
                   for j in range(N2)]
    
    # 对每一行执行INTT
    for idx in range(len(two_d_array)):
        two_d_array[idx] = DIF_INTT(two_d_array[idx], N1, Wn_f1, p)
        two_d_array[idx] = bit_reversed(two_d_array[idx])
    
    # ========== Stage 2：旋转因子 ==========
    print("  步骤2: 乘第一维旋转因子...")
    Wn1 = quick_power(g, (p - 1)//(N1*N2), p)
    Wn1_f1 = quick_power(Wn1, p - 2, p)
    
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    four_d_array[i][j][k][z] = (
                        two_d_array[N2*N3*z + k*N2 + j][i] *
                        quick_power(Wn1_f1, i*j, p)
                    ) % p
    
    print(F"  === 第一阶段后样本数据 ===")
    print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
    print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
    print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
    print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
    print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
    # ========== Stage 3：第 2 维 INTT ==========
    print("  步骤3: 第二维INTT (N2=64)...")
    s_max = int(math.log2(N2))
    Wn = quick_power(g, (p - 1)//N2, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    # 重新组织数据
    two_d_array_1 = [[four_d_array[i][j][k][z]
                      for j in range(N2)]
                     for z in range(N4)
                     for k in range(N3)
                     for i in range(N1)]
    
    # 对每一行执行INTT
    for idx in range(len(two_d_array_1)):
        two_d_array_1[idx] = DIF_INTT(two_d_array_1[idx], N2, Wn_f1, p)
        two_d_array_1[idx] = bit_reversed(two_d_array_1[idx])
    
    # ========== Stage 4：旋转因子 ==========
    print("  步骤4: 乘第二维旋转因子...")
    Wn2 = quick_power(g, (p - 1)//(N1*N2*N3), p)
    Wn2_f1 = quick_power(Wn2, p - 2, p)
    
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    four_d_array[i][j][k][z] = (
                        two_d_array_1[N1*N3*z + k*N1 + i][j] *
                        quick_power(Wn2_f1, k*(j*N1+i), p)
                    ) % p
    
    print(F"  === 第二阶段后样本数据 ===")
    print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
    print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
    print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
    print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
    print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
    # ========== Stage 5：第 3 维 INTT ==========
    print("  步骤5: 第三维INTT (N3=16)...")
    s_max = int(math.log2(N3))
    Wn = quick_power(g, (p - 1)//N3, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    # 重新组织数据
    two_d_array_2 = [[four_d_array[i][j][k][z]
                      for k in range(N3)]
                     for z in range(N4)
                     for j in range(N2)
                     for i in range(N1)]
    
    # 对每一行执行INTT
    for idx in range(len(two_d_array_2)):
        two_d_array_2[idx] = DIF_INTT(two_d_array_2[idx], N3, Wn_f1, p)
        two_d_array_2[idx] = bit_reversed(two_d_array_2[idx])
    
    # ========== Stage 6：旋转因子 ==========
    print("  步骤6: 乘第三维旋转因子...")
    Wn3 = quick_power(g, (p - 1)//(N1*N2*N3*N4), p)
    Wn3_f1 = quick_power(Wn3, p - 2, p)
    
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    four_d_array[i][j][k][z] = (
                        two_d_array_2[N1*N2*z + j*N1 + i][k] *
                        quick_power(Wn3_f1, z*(N1*N2*k + j*N1 + i), p)
                    ) % p
    
    print(F"  === 第三阶段后样本数据 ===")
    print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
    print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
    print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
    print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
    print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
    # ========== Stage 7：第 4 维 INTT ==========
    print("  步骤7: 第四维INTT (N4=2)...")
    s_max = int(math.log2(N4))
    Wn = quick_power(g, (p - 1)//N4, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    # 重新组织数据
    two_d_array_3 = [[four_d_array[i][j][k][z]
                      for z in range(N4)]
                     for k in range(N3)
                     for j in range(N2)
                     for i in range(N1)]
    
    # 对每一行执行INTT
    for idx in range(len(two_d_array_3)):
        two_d_array_3[idx] = DIF_INTT(two_d_array_3[idx], N4, Wn_f1, p)
        two_d_array_3[idx] = bit_reversed(two_d_array_3[idx])
    
    # 更新最终结果
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    four_d_array[i][j][k][z] = two_d_array_3[N1*N2*k + j*N1 + i][z]
    
    print(F"  === 第四阶段后样本数据 ===")
    print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
    print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
    print(f"  four_d_array[0][0][1][1] = {four_d_array[0][0][1][1]}")
    print(f"  four_d_array[0][0][7][0] = {four_d_array[0][0][7][0]}")
    print(f"  four_d_array[0][0][7][1] = {four_d_array[0][0][7][1]}")
    print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
    print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
    print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    
    return four_d_array, two_d_array_3

# ================== 验证函数 ==================
def verify_4d_intt_result(ntt_result, original_input):
    """验证4D-INTT结果是否正确"""
    # 将原始输入展平为一维数组
    x0 = []
    for i in range(N1):
        for j in range(N2):
            for k in range(N3):
                for z in range(N4):
                    x0.append(original_input[i][j][k][z])
    
    # 执行一步INTT作为基准
    Wn = quick_power(g, (p - 1)//N, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    x = x0.copy()
    x = DIF_INTT(x, N, Wn_f1, p)
    x = bit_reversed(x)
    
    # 将4D-INTT结果展平为一维数组
    xout = [0] * N
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    xout[i + j*N1 + k*N1*N2 + z*N1*N2*N3] = ntt_result[i][j][k][z]
    
    # 验证结果
    errors = []
    max_errors_to_show = 5
    
    for i in range(N):
        if xout[i] != x[i]:
            errors.append((i, xout[i], x[i]))
            if len(errors) >= max_errors_to_show:
                break
    
    if len(errors) == 0:
        print("✅ 4D-INTT计算结果验证通过！")
        return True
    else:
        print(f"❌ 4D-INTT计算结果验证失败！")
        print(f"   找到 {len(errors)} 个错误（最多显示{max_errors_to_show}个）:")
        for idx, (pos, out_val, expected_val) in enumerate(errors):
            print(f"   错误 {idx+1}: 位置 {pos}, 4D-INTT结果 = {out_val}, 一步INTT结果 = {expected_val}")
        
        # 计算总体错误率
        total_errors = 0
        for i in range(N):
            if xout[i] != x[i]:
                total_errors += 1
        
        print(f"   总体错误率: {total_errors}/{N} = {total_errors/N*100:.4f}%")
        return False

# ================== 主函数 ==================
def main():
    print("=" * 70)
    print("4D-INTT随机输入验证程序 (32x64x16x2)")
    print("=" * 70)
    
    # 询问是否重新生成输入
    generate_new = input("是否重新生成随机输入数据？(y/n, 默认y): ").strip().lower()
    
    if generate_new != 'n':
        print("\n步骤1：生成随机输入数据...")
        four_d_array = generate_boundary_4d_array()
        write_input_files(four_d_array)
        print("✅ 随机输入生成完成！")
        
        # 保存原始数据供验证使用
        original_input = [[[[four_d_array[i][j][k][z] for z in range(N4)] 
                            for k in range(N3)] 
                            for j in range(N2)] 
                            for i in range(N1)]
    else:
        print("\n步骤1：从input文件夹读取输入数据...")
        four_d_array = read_input_files()
        if four_d_array is None:
            print("❌ 读取输入数据失败，程序退出")
            return
        
        # 保存原始数据供验证使用
        original_input = [[[[four_d_array[i][j][k][z] for z in range(N4)] 
                            for k in range(N3)] 
                            for j in range(N2)] 
                            for i in range(N1)]
    
    # 打印输入样本
    print("\n📊 输入样本数据 (前2x2x2x2):")
    for i in range(min(2, N1)):
        for j in range(min(2, N2)):
            for k in range(min(2, N3)):
                for z in range(min(2, N4)):
                    print(f"  [{i}][{j}][{k}][{z}] = {four_d_array[i][j][k][z]}")
    
    # 步骤2：执行4D-INTT计算
    print("\n" + "=" * 70)
    print("步骤2：执行4D-INTT计算...")
    
    # 复制数据以避免修改原始输入
    four_d_array_copy = [[[[four_d_array[i][j][k][z] for z in range(N4)] 
                           for k in range(N3)] 
                           for j in range(N2)] 
                           for i in range(N1)]
    
    intt_result, two_d_array_3 = perform_4d_intt(four_d_array_copy)
    
    # 步骤3：保存4D-INTT输出结果
    print("\n步骤3：保存4D-INTT输出结果...")
    save_output_files(intt_result)
    
    # 步骤4：验证4D-INTT结果
    print("\n" + "=" * 70)
    print("步骤4：验证4D-INTT结果...")
    
    is_correct = verify_4d_intt_result(intt_result, original_input)
    
    # 打印输出样本
    print("\n📊 4D-INTT输出样本 (前2x2x2x2):")
    for i in range(min(2, N1)):
        for j in range(min(2, N2)):
            for k in range(min(2, N3)):
                for z in range(min(2, N4)):
                    print(f"  [{i}][{j}][{k}][{z}] = {intt_result[i][j][k][z]}")
    

    
    # 总结信息
    print("\n" + "=" * 70)
    print("程序执行完成！")
    print("生成的文件夹:")
    print("  - input/: 包含随机生成的输入数据文件 (4D-INTT格式)")
    print("  - output_verify/: 包含4D-INTT的输出结果文件")

    print("文件命名规则:")
    print("  - 输入: input_para{01-08}_{00-31}.txt，每个文件包含64行（十进制格式）")
    print("  - 输出: output_verify_para{001-256}_{0-1}.txt，每个文件包含128行（二进制格式）")
    print(f"总数据点数: {N} = {N1}×{N2}×{N3}×{N4}")
    print("4D-INTT算法: DIF-INTT（is_CTNTT=False）")
    
    if is_correct:
        print("🎉 验证结果: 4D-INTT计算正确！")
    else:
        print("⚠️ 验证结果: 4D-INTT计算有误！")
    
    print("=" * 70)

if __name__ == "__main__":
    main()
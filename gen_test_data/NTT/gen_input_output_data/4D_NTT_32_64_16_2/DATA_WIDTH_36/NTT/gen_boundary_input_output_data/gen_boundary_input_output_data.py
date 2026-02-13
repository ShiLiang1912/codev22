import os
import random
import math

# ================== 全局参数设置 ==================
# 设置随机种子以确保可复现性
random.seed(0)

# 模数和原根
p = 68718428161  # 36位模数
g = 7

# 维度参数
N1, N2, N3, N4 = 32, 64, 16, 2
N = N1 * N2 * N3 * N4

# ================== 辅助函数 ==================
def quick_power(a, b, mod):
    """快速幂算法"""
    res = 1
    while b:
        if b & 1:
            res = res * a % mod
        a = a * a % mod
        b >>= 1
    return res

def generate_table(root, n, q):
    """生成旋转因子表"""
    table = [1] * n
    for i in range(1, n):
        table[i] = (table[i - 1] * root) % q
    return table

def op21(a):
    """除以2取模运算"""
    if a % 2 == 0:
        return (a >> 1) % p
    else:
        return ((a >> 1) + ((p + 1) >> 1)) % p

def reverse_x(n, bit):
    """位反转"""
    h = 0
    for _ in range(bit):
        h = (h << 1) | (n & 1)
        n >>= 1
    return h

def bit_reversed(a, N):
    """位反转重排"""
    bit = int(math.log2(N))
    b = [0] * N
    for i in range(N):
        b[i] = a[reverse_x(i, bit)]
    return b

# ================== NTT 核心函数 ==================
def DIT_NTT(x, N, Wn):
    """时域抽取NTT"""
    s_max = int(math.log2(N))
    for s in range(1, s_max + 1):
        m = 1 << s
        for j in range(m // 2):
            w = quick_power(Wn, j * N // m, p)
            for k in range(N // m):
                idx1 = k * m + j
                idx2 = idx1 + m // 2
                tmp1 = x[idx1]
                tmp2 = x[idx2] * w % p
                x[idx1] = (tmp1 + tmp2) % p
                x[idx2] = (tmp1 - tmp2 + p) % p
    return x

def DIF_NTT(x, N, Wn):
    """频域抽取NTT"""
    s_max = int(math.log2(N))
    for s in range(s_max, 0, -1):
        m = 1 << s
        for j in range(m // 2):
            w = quick_power(Wn, j * N // m, p)
            for k in range(N // m):
                idx1 = k * m + j
                idx2 = idx1 + m // 2
                tmp1 = x[idx1]
                tmp2 = x[idx2]
                x[idx1] = (tmp1 + tmp2) % p
                x[idx2] = (tmp1 - tmp2 + p) * w % p
    return x

# ================== 文件操作函数 (并行度2) ==================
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
    bit_width = 36  # 数据位宽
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

    bit_width = 36  # 数据位宽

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


# ================== 4D-NTT 计算函数 ==================
def perform_4d_ntt(four_d_array):
    """执行4D-NTT计算"""
    is_CTNTT = True
    
    print("正在执行4D-NTT计算...")
    
    # ===== 第一维度NTT (N1 = 32) =====
    print("  步骤1: 第一维度NTT (N1=32)...")
    Wn = quick_power(g, (p-1)//N1, p)
    
    # 将4D数组转换为2D数组进行NTT
    two_d_array = [[0]*N1 for _ in range(N2 * N3 * N4)]
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    two_d_array[z * N3 * N2 + k * N2 + j][i] = four_d_array[i][j][k][z]
    
    # 对每一行执行NTT
    for row_idx, row in enumerate(two_d_array):

        if is_CTNTT:
            row[:] = bit_reversed(row, N1)
            row[:] = DIT_NTT(row, N1, Wn)
        else:
            row[:] = DIF_NTT(row, N1, Wn)
            row[:] = bit_reversed(row, N1)
    
    # 乘旋转因子
    Wn1 = quick_power(g, (p-1)//(N1*N2), p)
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    four_d_array[i][j][k][z] = two_d_array[N2*N3*z + k*N2 + j][i] * quick_power(Wn1, i*j, p) % p
    
    print(F"  === 第一阶段后样本数据 ===")
    print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
    print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
    print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
    print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
    print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
    # ===== 第二维度NTT (N2 = 64) =====
    print("  步骤2: 第二维度NTT (N2=64)...")
    Wn = quick_power(g, (p-1)//N2, p)
    
    # 重新组织数据
    two_d_array_1 = [[0]*N2 for _ in range(N1 * N3 * N4)]
    for z in range(N4):
        for k in range(N3):
            for i in range(N1):
                for j in range(N2):
                    two_d_array_1[N1*N3*z + k*N1 + i][j] = four_d_array[i][j][k][z]
    
    # 对每一行执行NTT
    for row_idx, row in enumerate(two_d_array_1):

        if is_CTNTT:
            row[:] = bit_reversed(row, N2)
            row[:] = DIT_NTT(row, N2, Wn)
        else:
            row[:] = DIF_NTT(row, N2, Wn)
            row[:] = bit_reversed(row, N2)
    
    # 乘旋转因子
    Wn2 = quick_power(g, (p-1)//(N1*N2*N3), p)
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    four_d_array[i][j][k][z] = two_d_array_1[N1*N3*z + k*N1 + i][j] * quick_power(Wn2, k*(j*N1+i), p) % p
    
    print(F"  === 第二阶段后样本数据 ===")
    print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
    print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
    print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
    print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
    print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
    # ===== 第三维度NTT (N3 = 16) =====
    print("  步骤3: 第三维度NTT (N3=16)...")
    Wn = quick_power(g, (p-1)//N3, p)
    
    # 重新组织数据
    two_d_array_2 = [[0]*N3 for _ in range(N1 * N2 * N4)]
    for z in range(N4):
        for j in range(N2):
            for i in range(N1):
                for k in range(N3):
                    two_d_array_2[N1*N2*z + j*N1 + i][k] = four_d_array[i][j][k][z]
    
    # 对每一行执行NTT
    for row_idx, row in enumerate(two_d_array_2):

        if is_CTNTT:
            row[:] = bit_reversed(row, N3)
            row[:] = DIT_NTT(row, N3, Wn)
        else:
            row[:] = DIF_NTT(row, N3, Wn)
            row[:] = bit_reversed(row, N3)
    
    # 乘旋转因子
    Wn3 = quick_power(g, (p-1)//(N1*N2*N3*N4), p)
    for z in range(N4):
        for k in range(N3):
            for j in range(N2):
                for i in range(N1):
                    four_d_array[i][j][k][z] = two_d_array_2[N1*N2*z + j*N1 + i][k] * quick_power(Wn3, z*(N1*N2*k+j*N1+i), p) % p
    
    print(F"  === 第三阶段后样本数据 ===")
    print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
    print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
    print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
    print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
    print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
    # ===== 第四维度NTT (N4 = 2) =====
    print("  步骤4: 第四维度NTT (N4=2)...")
    Wn = quick_power(g, (p-1)//N4, p)
    
    # 重新组织数据
    two_d_array_3 = [[0]*N4 for _ in range(N1 * N2 * N3)]
    for k in range(N3):
        for j in range(N2):
            for i in range(N1):
                for z in range(N4):
                    two_d_array_3[N1*N2*k + j*N1 + i][z] = four_d_array[i][j][k][z]
    
    # 对每一行执行NTT
    for row_idx, row in enumerate(two_d_array_3):

        if is_CTNTT:
            row[:] = bit_reversed(row, N4)
            row[:] = DIT_NTT(row, N4, Wn)
        else:
            row[:] = DIF_NTT(row, N4, Wn)
            row[:] = bit_reversed(row, N4)
    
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
    
    return four_d_array

# ================== 验证函数 ==================
def verify_4d_ntt_result(ntt_result, original_input):
    """验证4D-NTT结果是否正确"""
    # 将原始输入展平为一维数组
    x0 = []
    for i in range(N1):
        for j in range(N2):
            for k in range(N3):
                for z in range(N4):
                    x0.append(original_input[i][j][k][z])
    
    # 执行一步NTT作为基准
    Wn_full = quick_power(g, (p-1)//N, p)
    x = bit_reversed(x0.copy(), N)
    x = DIT_NTT(x, N, Wn_full)
    
    # 将4D-NTT结果展平为一维数组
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
        print("✅ 4D-NTT计算结果验证通过！")
        return True
    else:
        print(f"❌ 4D-NTT计算结果验证失败！")
        print(f"   找到 {len(errors)} 个错误（最多显示{max_errors_to_show}个）:")
        for idx, (pos, out_val, expected_val) in enumerate(errors):
            print(f"   错误 {idx+1}: 位置 {pos}, 4D-NTT结果 = {out_val}, 一步NTT结果 = {expected_val}")
        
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
    print("4D-NTT随机输入验证程序 (32x64x16x2) - 并行度2")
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
    
    # 步骤2：执行4D-NTT计算
    print("\n" + "=" * 70)
    print("步骤2：执行4D-NTT计算...")
    
    # 复制数据以避免修改原始输入
    four_d_array_copy = [[[[four_d_array[i][j][k][z] for z in range(N4)] 
                           for k in range(N3)] 
                           for j in range(N2)] 
                           for i in range(N1)]
    
    ntt_result = perform_4d_ntt(four_d_array_copy)
    
    # 步骤3：保存4D-NTT输出结果
    print("\n步骤3：保存4D-NTT输出结果...")
    save_output_files(ntt_result)
    
    # 步骤4：验证4D-NTT结果
    print("\n" + "=" * 70)
    print("步骤4：验证4D-NTT结果...")
    
    is_correct = verify_4d_ntt_result(ntt_result, original_input)
    
    # 打印输出样本
    print("\n📊 4D-NTT输出样本 (前2x2x2x2):")
    for i in range(min(2, N1)):
        for j in range(min(2, N2)):
            for k in range(min(2, N3)):
                for z in range(min(2, N4)):
                    print(f"  [{i}][{j}][{k}][{z}] = {ntt_result[i][j][k][z]}")
    
    # 总结信息
    print("\n" + "=" * 70)
    print("程序执行完成！")
    print("生成的文件夹:")
    print("  - input/: 包含随机生成的输入数据文件 (4D-NTT格式，并行度2)")
    print("  - output_verify/: 包含4D-NTT的输出结果文件")

    print("文件命名规则 (并行度2):")
    print("  - 输入: input_para{01-02}_{00-31}.txt，每个文件包含1024行")
    print("  - 输出: output_verify_para{001-128}_{0-1}.txt，每个文件包含128行")
    print(f"总数据点数: {N} = {N1}×{N2}×{N3}×{N4}")
    print("4D-NTT算法: DIT-NTT（is_CTNTT=True）")
    print("并行度: 2")
    
    if is_correct:
        print("🎉 验证结果: 4D-NTT计算正确！")
    else:
        print("⚠️ 验证结果: 4D-NTT计算有误！")
    
    print("=" * 70)

if __name__ == "__main__":
    main()

# import os
# import random
# import math

# # ================== 全局参数设置 ==================
# # 设置随机种子以确保可复现性
# random.seed(0)

# # 模数和原根
# p = 68718428161  # 36位模数
# g = 7

# # 维度参数
# N1, N2, N3, N4 = 32, 64, 16, 2
# N = N1 * N2 * N3 * N4

# # ================== 辅助函数 ==================
# def quick_power(a, b, mod):
#     """快速幂算法"""
#     res = 1
#     while b:
#         if b & 1:
#             res = res * a % mod
#         a = a * a % mod
#         b >>= 1
#     return res

# def generate_table(root, n, q):
#     """生成旋转因子表"""
#     table = [1] * n
#     for i in range(1, n):
#         table[i] = (table[i - 1] * root) % q
#     return table

# def op21(a):
#     """除以2取模运算"""
#     if a % 2 == 0:
#         return (a >> 1) % p
#     else:
#         return ((a >> 1) + ((p + 1) >> 1)) % p

# def reverse_x(n, bit):
#     """位反转"""
#     h = 0
#     for _ in range(bit):
#         h = (h << 1) | (n & 1)
#         n >>= 1
#     return h

# def bit_reversed(a, N):
#     """位反转重排"""
#     bit = int(math.log2(N))
#     b = [0] * N
#     for i in range(N):
#         b[i] = a[reverse_x(i, bit)]
#     return b

# # ================== NTT 核心函数 ==================
# def DIT_NTT(x, N, Wn):
#     """时域抽取NTT"""
#     s_max = int(math.log2(N))
#     for s in range(1, s_max + 1):
#         m = 1 << s
#         for j in range(m // 2):
#             w = quick_power(Wn, j * N // m, p)
#             for k in range(N // m):
#                 idx1 = k * m + j
#                 idx2 = idx1 + m // 2
#                 tmp1 = x[idx1]
#                 tmp2 = x[idx2] * w % p
#                 x[idx1] = (tmp1 + tmp2) % p
#                 x[idx2] = (tmp1 - tmp2 + p) % p
#     return x

# def DIF_NTT(x, N, Wn):
#     """频域抽取NTT"""
#     s_max = int(math.log2(N))
#     for s in range(s_max, 0, -1):
#         m = 1 << s
#         for j in range(m // 2):
#             w = quick_power(Wn, j * N // m, p)
#             for k in range(N // m):
#                 idx1 = k * m + j
#                 idx2 = idx1 + m // 2
#                 tmp1 = x[idx1]
#                 tmp2 = x[idx2]
#                 x[idx1] = (tmp1 + tmp2) % p
#                 x[idx2] = (tmp1 - tmp2 + p) * w % p
#     return x

# # ================== 文件操作函数 (并行度2) ==================
# def generate_random_4d_array():
#     """生成随机的4D数组"""
#     print("正在生成随机4D数组...")
#     four_d_array = [[[[random.randint(0, p-1) for z in range(N4)] 
#                       for k in range(N3)] 
#                       for j in range(N2)] 
#                       for i in range(N1)]
#     return four_d_array

# def write_input_files(four_d_array):
#     """将输入数据写入文件（按照4D-NTT格式，并行度2）"""
#     bit_width = 36  # 数据位宽
#     output_dir = "input"
#     os.makedirs(output_dir, exist_ok=True)
    
#     print("正在写入输入文件（4D-NTT格式，并行度2）...")
    
#     # 清空现有文件（如果存在）
#     for filename in os.listdir(output_dir):
#         if filename.startswith("input_para"):
#             os.remove(os.path.join(output_dir, filename))
    
#     # 用字典缓存所有文件的内容
#     file_contents = {}
    
#     # 并行度2：将64个j分为2组，每组32个j
#     # 对于每个z,k,i,group,j
#     for z in range(N4):
#         for k in range(N3):
#             for i in range(N1):
#                 for group in range(2):  # 改为2组
#                     for j in range(group*32, (group+1)*32):  # 每组32个j
#                         para_index = (j % 2) + 1  # 并行度索引1-2
#                         filename = os.path.join(output_dir, f"input_para{para_index:02d}_{i:02d}.txt")
#                         value = four_d_array[i][j][k][z]
#                         # 使用二进制格式
#                         bin_str = format(value, f'0{bit_width}b')
                        
#                         if filename not in file_contents:
#                             file_contents[filename] = []
#                         file_contents[filename].append(bin_str)
    
#     # 一次性写入所有文件
#     for filename, lines in file_contents.items():
#         with open(filename, "w") as f:
#             f.write("\n".join(lines) + "\n")
    
#     print(f"✅ 随机输入数据已保存到 {output_dir} 文件夹")
    
#     # 同时保存原始数值用于验证
#     with open("input_4d_values.txt", "w") as f:
#         f.write("随机输入数据（4D数组，显示前2x2x2x2）:\n")
#         for i in range(min(2, N1)):
#             for j in range(min(2, N2)):
#                 for k in range(min(2, N3)):
#                     for z in range(min(2, N4)):
#                         f.write(f"  [{i}][{j}][{k}][{z}] = {four_d_array[i][j][k][z]}\n")
#     print("✅ 4D样本数据已保存到 input_4d_values.txt")

# def read_input_files():
#     """从input文件夹读取4D输入数据（并行度2）"""
#     input_dir = "input"
    
#     # 检查是否存在input文件夹
#     if not os.path.exists(input_dir):
#         print(f"❌ 错误：找不到 {input_dir} 文件夹")
#         return None
    
#     print("正在读取输入文件（4D-NTT格式，并行度2）...")
    
#     # 初始化4D数组
#     four_d_array = [[[[0 for z in range(N4)] 
#                       for k in range(N3)] 
#                       for j in range(N2)] 
#                       for i in range(N1)]
    
#     # 先读取所有文件内容
#     file_data = {}
#     for para_index in range(1, 3):  # 1-2
#         for i in range(N1):  # 0-31
#             filename = os.path.join(input_dir, f"input_para{para_index:02d}_{i:02d}.txt")
            
#             if not os.path.exists(filename):
#                 print(f"❌ 错误：找不到文件 {filename}")
#                 return None
            
#             try:
#                 with open(filename, "r") as f:
#                     lines = [line.strip() for line in f.readlines()]
#                     file_data[(para_index, i)] = lines
#             except Exception as e:
#                 print(f"❌ 读取文件 {filename} 时出错: {e}")
#                 return None
    
#     # 根据并行度2的规则解析数据
#     # 对于每个z,k,i,group,j
#     for z in range(N4):
#         for k in range(N3):
#             for i in range(N1):
#                 for group in range(2):  # 2组
#                     for j in range(group*32, (group+1)*32):  # 每组32个j
#                         para_index = (j % 2) + 1
#                         filename_key = (para_index, i)
                        
#                         if filename_key in file_data:
#                             # 计算在文件中的位置
#                             # 文件中的行顺序：先按z，再按k，再按group中的位置
#                             # 每个文件有 N4 * N3 * 32 行
#                             line_idx = z * (N3 * 32) + k * 32 + (j % 32)
                            
#                             if line_idx < len(file_data[filename_key]):
#                                 bin_str = file_data[filename_key][line_idx]
#                                 value = int(bin_str, 2)
#                                 four_d_array[i][j][k][z] = value
#                             else:
#                                 print(f"⚠️ 警告：文件 {filename_key} 的行数不足")
#                         else:
#                             print(f"⚠️ 警告：找不到文件索引 {filename_key}")
    
#     print(f"✅ 成功读取4D输入数据")
#     return four_d_array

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
    
#     # 计算输出文件数量：64个para，每个para有两个z文件
#     # para索引从1到64，对应j_base从0到31，k_base从0到1
#     # 实际上，我们需要将j维度(64)和k维度(16)映射到64个para
#     # 一种合理的映射：para_index = j_base * 2 + k_base + 1
#     # 其中j_base = 0~31, k_base = 0~1
    
#     # 修改后的输出文件生成逻辑
#     for j_base in range(32):  # j_base = 0~31
#         for k_base in range(2):  # k_base = 0~1
#             para_index = j_base * 2 + k_base + 1
            
#             # 对于每个z（0和1）
#             for z in range(N4):
#                 filename = os.path.join(output_dir, f"output_verify_para{para_index:03d}_{z}.txt")
                
#                 with open(filename, "w") as f:
#                     # 每个文件包含32个i，每个i对应2个k和2个j的组合
#                     for i in range(N1):
#                         # 第一个k：k_base*8
#                         k1 = k_base * 8
#                         # 第二个k：k_base*8+1
#                         k2 = k_base * 8 + 1
#                         # 第三个k：k_base*8+2
#                         k3 = k_base * 8 + 2
#                         # 第四个k：k_base*8+3
#                         k4 = k_base * 8 + 3
#                         # 第五个k：k_base*8+4
#                         k5 = k_base * 8 + 4
#                         # 第六个k：k_base*8+5
#                         k6 = k_base * 8 + 5
#                         # 第七个k：k_base*8+6
#                         k7 = k_base * 8 + 6
#                         # 第八个k：k_base*8+7
#                         k8 = k_base * 8 + 7
                        
#                         # 第一个j：j_base
#                         j1 = j_base
#                         # 第二个j：j_base+32
#                         j2 = j_base + 32
                        
#                         # 写入8行数据，每个k对应一个j
#                         for k in [k1, k2, k3, k4, k5, k6, k7, k8]:
#                             # 对于j1
#                             value1 = four_d_array[i][j1][k][z]
#                             bin_str1 = format(value1, f'0{bit_width}b')
#                             f.write(f"{bin_str1}\n")
                            
#                             # 对于j2
#                             value2 = four_d_array[i][j2][k][z]
#                             bin_str2 = format(value2, f'0{bit_width}b')
#                             f.write(f"{bin_str2}\n")
    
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

# # ================== 4D-NTT 计算函数 ==================
# def perform_4d_ntt(four_d_array):
#     """执行4D-NTT计算"""
#     is_CTNTT = True
    
#     print("正在执行4D-NTT计算...")
    
#     # ===== 第一维度NTT (N1 = 32) =====
#     print("  步骤1: 第一维度NTT (N1=32)...")
#     Wn = quick_power(g, (p-1)//N1, p)
    
#     # 将4D数组转换为2D数组进行NTT
#     two_d_array = [[0]*N1 for _ in range(N2 * N3 * N4)]
#     for z in range(N4):
#         for k in range(N3):
#             for j in range(N2):
#                 for i in range(N1):
#                     two_d_array[z * N3 * N2 + k * N2 + j][i] = four_d_array[i][j][k][z]
    
#     # 对每一行执行NTT
#     for row_idx, row in enumerate(two_d_array):
#         if row_idx % 500 == 0:  # 进度显示
#             print(f"    正在处理第一维NTT，进度: {row_idx}/{len(two_d_array)}")
#         if is_CTNTT:
#             row[:] = bit_reversed(row, N1)
#             row[:] = DIT_NTT(row, N1, Wn)
#         else:
#             row[:] = DIF_NTT(row, N1, Wn)
#             row[:] = bit_reversed(row, N1)
    
#     # 乘旋转因子
#     Wn1 = quick_power(g, (p-1)//(N1*N2), p)
#     for z in range(N4):
#         for k in range(N3):
#             for j in range(N2):
#                 for i in range(N1):
#                     four_d_array[i][j][k][z] = two_d_array[N2*N3*z + k*N2 + j][i] * quick_power(Wn1, i*j, p) % p
    
#     print(F"  === 第一阶段后样本数据 ===")
#     print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
#     print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
#     print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
#     print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
#     print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
#     print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
#     # ===== 第二维度NTT (N2 = 64) =====
#     print("  步骤2: 第二维度NTT (N2=64)...")
#     Wn = quick_power(g, (p-1)//N2, p)
    
#     # 重新组织数据
#     two_d_array_1 = [[0]*N2 for _ in range(N1 * N3 * N4)]
#     for z in range(N4):
#         for k in range(N3):
#             for i in range(N1):
#                 for j in range(N2):
#                     two_d_array_1[N1*N3*z + k*N1 + i][j] = four_d_array[i][j][k][z]
    
#     # 对每一行执行NTT
#     for row_idx, row in enumerate(two_d_array_1):
#         if row_idx % 500 == 0:  # 进度显示
#             print(f"    正在处理第二维NTT，进度: {row_idx}/{len(two_d_array_1)}")
#         if is_CTNTT:
#             row[:] = bit_reversed(row, N2)
#             row[:] = DIT_NTT(row, N2, Wn)
#         else:
#             row[:] = DIF_NTT(row, N2, Wn)
#             row[:] = bit_reversed(row, N2)
    
#     # 乘旋转因子
#     Wn2 = quick_power(g, (p-1)//(N1*N2*N3), p)
#     for z in range(N4):
#         for k in range(N3):
#             for j in range(N2):
#                 for i in range(N1):
#                     four_d_array[i][j][k][z] = two_d_array_1[N1*N3*z + k*N1 + i][j] * quick_power(Wn2, k*(j*N1+i), p) % p
    
#     print(F"  === 第二阶段后样本数据 ===")
#     print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
#     print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
#     print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
#     print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
#     print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
#     print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
#     # ===== 第三维度NTT (N3 = 16) =====
#     print("  步骤3: 第三维度NTT (N3=16)...")
#     Wn = quick_power(g, (p-1)//N3, p)
    
#     # 重新组织数据
#     two_d_array_2 = [[0]*N3 for _ in range(N1 * N2 * N4)]
#     for z in range(N4):
#         for j in range(N2):
#             for i in range(N1):
#                 for k in range(N3):
#                     two_d_array_2[N1*N2*z + j*N1 + i][k] = four_d_array[i][j][k][z]
    
#     # 对每一行执行NTT
#     for row_idx, row in enumerate(two_d_array_2):
#         if row_idx % 500 == 0:  # 进度显示
#             print(f"    正在处理第三维NTT，进度: {row_idx}/{len(two_d_array_2)}")
#         if is_CTNTT:
#             row[:] = bit_reversed(row, N3)
#             row[:] = DIT_NTT(row, N3, Wn)
#         else:
#             row[:] = DIF_NTT(row, N3, Wn)
#             row[:] = bit_reversed(row, N3)
    
#     # 乘旋转因子
#     Wn3 = quick_power(g, (p-1)//(N1*N2*N3*N4), p)
#     for z in range(N4):
#         for k in range(N3):
#             for j in range(N2):
#                 for i in range(N1):
#                     four_d_array[i][j][k][z] = two_d_array_2[N1*N2*z + j*N1 + i][k] * quick_power(Wn3, z*(N1*N2*k+j*N1+i), p) % p
    
#     print(F"  === 第三阶段后样本数据 ===")
#     print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
#     print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
#     print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
#     print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
#     print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
#     print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
    
#     # ===== 第四维度NTT (N4 = 2) =====
#     print("  步骤4: 第四维度NTT (N4=2)...")
#     Wn = quick_power(g, (p-1)//N4, p)
    
#     # 重新组织数据
#     two_d_array_3 = [[0]*N4 for _ in range(N1 * N2 * N3)]
#     for k in range(N3):
#         for j in range(N2):
#             for i in range(N1):
#                 for z in range(N4):
#                     two_d_array_3[N1*N2*k + j*N1 + i][z] = four_d_array[i][j][k][z]
    
#     # 对每一行执行NTT
#     for row_idx, row in enumerate(two_d_array_3):
#         if row_idx % 500 == 0:  # 进度显示
#             print(f"    正在处理第四维NTT，进度: {row_idx}/{len(two_d_array_3)}")
#         if is_CTNTT:
#             row[:] = bit_reversed(row, N4)
#             row[:] = DIT_NTT(row, N4, Wn)
#         else:
#             row[:] = DIF_NTT(row, N4, Wn)
#             row[:] = bit_reversed(row, N4)
    
#     # 更新最终结果
#     for z in range(N4):
#         for k in range(N3):
#             for j in range(N2):
#                 for i in range(N1):
#                     four_d_array[i][j][k][z] = two_d_array_3[N1*N2*k + j*N1 + i][z]
    
#     print(F"  === 第四阶段后样本数据 ===")
#     print(f"  four_d_array[0][0][0][0] = {four_d_array[0][0][0][0]}")
#     print(f"  four_d_array[0][0][0][1] = {four_d_array[0][0][0][1]}")
#     print(f"  four_d_array[0][0][1][0] = {four_d_array[0][0][1][0]}")
#     print(f"  four_d_array[0][0][1][1] = {four_d_array[0][0][1][1]}")
#     print(f"  four_d_array[0][0][7][0] = {four_d_array[0][0][7][0]}")
#     print(f"  four_d_array[0][0][7][1] = {four_d_array[0][0][7][1]}")
#     print(f"  four_d_array[0][32][0][0] = {four_d_array[0][32][0][0]}")
#     print(f"  four_d_array[0][32][1][0] = {four_d_array[0][32][1][0]}")
#     print(f"  four_d_array[0][32][0][1] = {four_d_array[0][32][0][1]}")
    
#     return four_d_array

# # ================== 验证函数 ==================
# def verify_4d_ntt_result(ntt_result, original_input):
#     """验证4D-NTT结果是否正确"""
#     # 将原始输入展平为一维数组
#     x0 = []
#     for i in range(N1):
#         for j in range(N2):
#             for k in range(N3):
#                 for z in range(N4):
#                     x0.append(original_input[i][j][k][z])
    
#     # 执行一步NTT作为基准
#     Wn_full = quick_power(g, (p-1)//N, p)
#     x = bit_reversed(x0.copy(), N)
#     x = DIT_NTT(x, N, Wn_full)
    
#     # 将4D-NTT结果展平为一维数组
#     xout = [0] * N
#     for z in range(N4):
#         for k in range(N3):
#             for j in range(N2):
#                 for i in range(N1):
#                     xout[i + j*N1 + k*N1*N2 + z*N1*N2*N3] = ntt_result[i][j][k][z]
    
#     # 验证结果
#     errors = []
#     max_errors_to_show = 5
    
#     for i in range(N):
#         if xout[i] != x[i]:
#             errors.append((i, xout[i], x[i]))
#             if len(errors) >= max_errors_to_show:
#                 break
    
#     if len(errors) == 0:
#         print("✅ 4D-NTT计算结果验证通过！")
#         return True
#     else:
#         print(f"❌ 4D-NTT计算结果验证失败！")
#         print(f"   找到 {len(errors)} 个错误（最多显示{max_errors_to_show}个）:")
#         for idx, (pos, out_val, expected_val) in enumerate(errors):
#             print(f"   错误 {idx+1}: 位置 {pos}, 4D-NTT结果 = {out_val}, 一步NTT结果 = {expected_val}")
        
#         # 计算总体错误率
#         total_errors = 0
#         for i in range(N):
#             if xout[i] != x[i]:
#                 total_errors += 1
        
#         print(f"   总体错误率: {total_errors}/{N} = {total_errors/N*100:.4f}%")
#         return False

# # ================== 主函数 ==================
# def main():
#     print("=" * 70)
#     print("4D-NTT随机输入验证程序 (32x64x16x2) - 并行度2")
#     print("=" * 70)
    
#     # 询问是否重新生成输入
#     generate_new = input("是否重新生成随机输入数据？(y/n, 默认y): ").strip().lower()
    
#     if generate_new != 'n':
#         print("\n步骤1：生成随机输入数据...")
#         four_d_array = generate_random_4d_array()
#         write_input_files(four_d_array)
#         print("✅ 随机输入生成完成！")
        
#         # 保存原始数据供验证使用
#         original_input = [[[[four_d_array[i][j][k][z] for z in range(N4)] 
#                             for k in range(N3)] 
#                             for j in range(N2)] 
#                             for i in range(N1)]
#     else:
#         print("\n步骤1：从input文件夹读取输入数据...")
#         four_d_array = read_input_files()
#         if four_d_array is None:
#             print("❌ 读取输入数据失败，程序退出")
#             return
        
#         # 保存原始数据供验证使用
#         original_input = [[[[four_d_array[i][j][k][z] for z in range(N4)] 
#                             for k in range(N3)] 
#                             for j in range(N2)] 
#                             for i in range(N1)]
    
#     # 打印输入样本
#     print("\n📊 输入样本数据 (前2x2x2x2):")
#     for i in range(min(2, N1)):
#         for j in range(min(2, N2)):
#             for k in range(min(2, N3)):
#                 for z in range(min(2, N4)):
#                     print(f"  [{i}][{j}][{k}][{z}] = {four_d_array[i][j][k][z]}")
    
#     # 步骤2：执行4D-NTT计算
#     print("\n" + "=" * 70)
#     print("步骤2：执行4D-NTT计算...")
    
#     # 复制数据以避免修改原始输入
#     four_d_array_copy = [[[[four_d_array[i][j][k][z] for z in range(N4)] 
#                            for k in range(N3)] 
#                            for j in range(N2)] 
#                            for i in range(N1)]
    
#     ntt_result = perform_4d_ntt(four_d_array_copy)
    
#     # 步骤3：保存4D-NTT输出结果
#     print("\n步骤3：保存4D-NTT输出结果...")
#     save_output_files(ntt_result)
    
#     # 步骤4：验证4D-NTT结果
#     print("\n" + "=" * 70)
#     print("步骤4：验证4D-NTT结果...")
    
#     is_correct = verify_4d_ntt_result(ntt_result, original_input)
    
#     # 打印输出样本
#     print("\n📊 4D-NTT输出样本 (前2x2x2x2):")
#     for i in range(min(2, N1)):
#         for j in range(min(2, N2)):
#             for k in range(min(2, N3)):
#                 for z in range(min(2, N4)):
#                     print(f"  [{i}][{j}][{k}][{z}] = {ntt_result[i][j][k][z]}")
    
#     # 总结信息
#     print("\n" + "=" * 70)
#     print("程序执行完成！")
#     print("生成的文件夹:")
#     print("  - input/: 包含随机生成的输入数据文件 (4D-NTT格式，并行度2)")
#     print("  - output_verify/: 包含4D-NTT的输出结果文件")
#     print("生成的文件:")
#     print("  - input_4d_values.txt: 输入数据的数值样本")
#     print("  - output_4d_values.txt: 输出数据的数值样本")
#     print("文件命名规则 (并行度2):")
#     print("  - 输入: input_para{01-02}_{00-31}.txt，每个文件包含1024行")
#     print("  - 输出: output_verify_para{001-064}_{0-1}.txt，每个文件包含512行")
#     print(f"总数据点数: {N} = {N1}×{N2}×{N3}×{N4}")
#     print("4D-NTT算法: DIT-NTT（is_CTNTT=True）")
#     print("并行度: 2")
    
#     if is_correct:
#         print("🎉 验证结果: 4D-NTT计算正确！")
#     else:
#         print("⚠️ 验证结果: 4D-NTT计算有误！")
    
#     print("=" * 70)

# if __name__ == "__main__":
#     main()
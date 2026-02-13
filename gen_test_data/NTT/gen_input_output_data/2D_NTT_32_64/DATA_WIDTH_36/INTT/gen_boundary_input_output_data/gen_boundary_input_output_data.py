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
N1, N2 = 32, 64
N = N1 * N2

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

# ================== NTT/INTT 核心函数 ==================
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

def DIT_INTT(x, N, Wn_f1):
    """时域抽取INTT"""
    s_max = int(math.log2(N))
    for s in range(1, s_max + 1):
        m = 1 << s
        for j in range(m // 2):
            w = quick_power(Wn_f1, j * N // m, p)
            for k in range(N // m):
                idx1 = k * m + j
                idx2 = idx1 + m // 2
                t1 = x[idx1]
                t2 = x[idx2] * w % p
                x[idx1] = op21(t1 + t2) % p
                x[idx2] = op21(t1 - t2 + p) % p
    return x

def DIF_INTT(x, N, Wn_f1):
    """频域抽取INTT"""
    s_max = int(math.log2(N))
    for s in range(s_max, 0, -1):
        m = 1 << s
        for j in range(m // 2):
            w = quick_power(Wn_f1, j * N // m, p)
            for k in range(N // m):
                idx1 = k * m + j
                idx2 = idx1 + m // 2
                tmp1 = x[idx1]
                tmp2 = x[idx2]
                x[idx1] = (tmp1 + tmp2) % p
                x[idx2] = (tmp1 - tmp2 + p) * w % p
    return x

def DIF_INTT_NR(x, N, Wn_f1):
    """频域抽取INTT（使用除以2操作）"""
    s_max = int(math.log2(N))
    for s in range(s_max, 0, -1):
        m = 1 << s
        for j in range(m // 2):
            w = quick_power(Wn_f1, j * N // m, p)
            for k in range(N // m):
                idx1 = k * m + j
                idx2 = idx1 + m // 2
                t1 = x[idx1]
                t2 = x[idx2]
                x[idx1] = op21(t1 + t2) % p
                diff = (t1 - t2 + p) % p
                prod = diff * w % p
                x[idx2] = op21(prod)
    return x

# ================== 文件操作函数 ==================
def generate_random_input():
    """生成4个poly的随机输入数据"""
    # 生成4个poly，每个poly是一个32x64的随机矩阵
    all_poly_data = []
    for poly_idx in range(4):  # 4个poly
        poly_data = [[random.randint(0, p-1) for j in range(N2)] for i in range(N1)]
        all_poly_data.append(poly_data)
    return all_poly_data
def generate_boundary_input():
    """生成4个poly的边界输入数据（仅包含 0 和 p-1）"""
    
    all_poly_data = []
    
    for poly_idx in range(4):  # 4个poly
        poly_data = [
            [
                0 if random.getrandbits(1) == 0 else p - 1
                for j in range(N2)
            ]
            for i in range(N1)
        ]
        all_poly_data.append(poly_data)
    
    return all_poly_data
def write_input_files(all_poly_data):
    """将输入数据写入文件（按照新格式）"""
    bit_width = 36  # 数据位宽
    output_dir = "input"
    os.makedirs(output_dir, exist_ok=True)
    
    print("正在写入输入文件...")
    
    # 清空现有文件（如果存在）
    for filename in os.listdir(output_dir):
        if filename.startswith("input_poly"):
            os.remove(os.path.join(output_dir, filename))
    
    # 用字典缓存所有文件的内容
    file_contents = {}
    
    for poly_idx, poly_data in enumerate(all_poly_data):
        poly_num = poly_idx + 1  # poly编号从1开始
        for i in range(N1):
            for j in range(N2):
                filename = os.path.join(output_dir, f"input_poly{poly_num:02d}_{i:02d}.txt")
                value = poly_data[i][j]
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
    """从input文件夹读取输入数据"""
    input_dir = "input"
    all_poly_data = []
    
    # 检查是否存在input文件夹
    if not os.path.exists(input_dir):
        print(f"❌ 错误：找不到 {input_dir} 文件夹")
        return None
    
    print("正在读取输入文件...")
    
    # 对于每个poly（1-4）
    for poly_num in range(1, 5):
        poly_data = [[0 for _ in range(N2)] for _ in range(N1)]
        
        # 对于每个i（0-31）
        for i in range(N1):
            filename = os.path.join(input_dir, f"input_poly{poly_num:02d}_{i:02d}.txt")
            
            if not os.path.exists(filename):
                print(f"❌ 错误：找不到文件 {filename}")
                return None
            
            try:
                with open(filename, "r") as f:
                    lines = f.readlines()
                    # 每行应该有N2个二进制字符串
                    if len(lines) != N2:
                        print(f"⚠️ 警告：文件 {filename} 的行数不正确，期望 {N2} 行，实际 {len(lines)} 行")
                    
                    for j, line in enumerate(lines):
                        if j >= N2:
                            break
                        bin_str = line.strip()
                        value = int(bin_str, 2)
                        poly_data[i][j] = value
            except Exception as e:
                print(f"❌ 读取文件 {filename} 时出错: {e}")
                return None
        
        all_poly_data.append(poly_data)
    
    print(f"✅ 成功读取 {len(all_poly_data)} 个poly的输入数据")
    return all_poly_data

def save_output_files(all_poly_results):
    """将输出数据保存到文件（按照新格式）"""
    output_dir = "output_verify"
    os.makedirs(output_dir, exist_ok=True)
    
    print("正在写入输出文件...")
    
    # 清空现有文件（如果存在）
    for filename in os.listdir(output_dir):
        if filename.startswith("output_verify_poly"):
            os.remove(os.path.join(output_dir, filename))
    
    bit_width = 36  # 数据位宽
    
    # 对于每个poly和每个j，创建一个文件，每个文件包含N1行
    for poly_idx, poly_result in enumerate(all_poly_results):
        poly_num = poly_idx + 1  # poly编号从1开始
        for j in range(N2):  # 列索引
            filename = os.path.join(output_dir, f"output_verify_poly{poly_num:02d}_{j:02d}.txt")
            with open(filename, "w") as f:
                # 写入这一列的所有N1个值（按行）
                for i in range(N1):
                    value = poly_result[i][j]
                    bin_str = format(value, f'0{bit_width}b')
                    f.write(f"{bin_str}\n")
    
    print(f"✅ 2D-INTT输出结果已保存到 {output_dir} 文件夹")
    


# ================== 2D-INTT 计算函数 ==================
def perform_2d_intt(poly_data, poly_num):
    """对单个poly执行2D-INTT计算"""
    is_CTNTT = False  # 使用DIF-INTT
    
    print(f"  正在处理 Poly {poly_num}...")
    
    # 计算N的逆元
    N_inv = modinv(N, p)
    print(f"    N的逆元 N_inv = {N_inv}")
    
    # 阶段1：第一个 INTT
    two_d_array = [[0]*N1 for _ in range(N2)]
    
    for j in range(N2):
        for i in range(N1):
            two_d_array[j][i] = poly_data[i][j]
    
    s_max = int(math.log2(N1))
    Wn = quick_power(g, (p - 1) // N1, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    # 使用DIF-INTT（因为is_CTNTT=False）
    for row in two_d_array:
        row[:] = DIF_INTT(row, N1, Wn_f1)
        row[:] = bit_reversed(row, N1)
    
    # 阶段2：乘旋转因子
    Wn1 = quick_power(g, (p - 1) // (N1 * N2), p)
    Wn1_f1 = quick_power(Wn1, p - 2, p)
    
    for j in range(N2):
        for i in range(N1):
            poly_data[i][j] = two_d_array[j][i] * quick_power(Wn1_f1, i * j, p) % p
    
    # 乘以N的逆元
    for j in range(N2):
        for i in range(N1):
            poly_data[i][j] = poly_data[i][j] * N_inv % p
    
    # 打印中间结果
    if poly_num == 1:  # 只打印第一个poly的中间结果
        print(f"    === Poly {poly_num} 第一阶段INTT后样本数据 ===")
        print(f"    poly_data[0][0] = {poly_data[0][0]}")
        print(f"    poly_data[1][0] = {poly_data[1][0]}")
        print(f"    poly_data[31][0] = {poly_data[N1-1][0]}")
        print(f"    poly_data[0][1] = {poly_data[0][1]}")
        print(f"    poly_data[1][1] = {poly_data[1][1]}")
        print(f"    poly_data[31][1] = {poly_data[N1-1][1]}")
    
    # 阶段3：第二个 INTT
    two_d_array_1 = [[0]*N2 for _ in range(N1)]
    
    for i in range(N1):
        for j in range(N2):
            two_d_array_1[i][j] = poly_data[i][j]
    
    s_max = int(math.log2(N2))
    Wn = quick_power(g, (p - 1) // N2, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    # 使用DIF-INTT（因为is_CTNTT=False）
    for row in two_d_array_1:
        row[:] = DIF_INTT(row, N2, Wn_f1)
        row[:] = bit_reversed(row, N2)
    
    # 更新最终结果
    for j in range(N2):
        for i in range(N1):
            poly_data[i][j] = two_d_array_1[i][j]
    
    return poly_data

# ================== 验证函数 ==================
def verify_result(poly_result, original_input, poly_num):
    """验证单个poly的2D-INTT结果是否正确"""
    # 将原始输入展平为一维数组
    x0 = []
    for i in range(N1):
        for j in range(N2):
            x0.append(original_input[i][j])
    
    # 执行一步INTT作为基准
    Wn = quick_power(g, (p - 1) // N, p)
    Wn_f1 = quick_power(Wn, p - 2, p)
    
    x = x0.copy()
    x = DIF_INTT_NR(x, N, Wn_f1)
    x = bit_reversed(x, N)
    
    # 将2D-INTT结果展平为一维数组
    xout = [0] * N
    for j in range(N2):
        for i in range(N1):
            xout[i + j * N1] = poly_result[i][j]
    
    # 验证结果
    errors = []
    for i in range(N):
        if xout[i] != x[i]:
            errors.append((i, xout[i], x[i]))
            if len(errors) > 5:  # 最多记录5个错误
                break
    
    if len(errors) == 0:
        print(f"    ✅ Poly {poly_num}: 2D-INTT计算结果验证通过！")
        return True
    else:
        print(f"    ❌ Poly {poly_num}: 2D-INTT计算结果验证失败！")
        for idx, (pos, out_val, expected_val) in enumerate(errors[:3]):  # 只显示前3个错误
            print(f"      错误 {idx+1}: 位置 {pos}, 2D-INTT结果 = {out_val}, 一步INTT结果 = {expected_val}")
        return False

# ================== 主函数 ==================
def main():
    print("=" * 60)
    print("2D-INTT随机输入验证程序 (32x64, 4个poly)")
    print("=" * 60)
    
    # 询问是否重新生成输入
    generate_new = input("是否重新生成随机输入数据？(y/n, 默认y): ").strip().lower()
    if generate_new != 'n':
        print("\n步骤1：生成随机输入数据...")
        all_poly_data = generate_boundary_input()
        write_input_files(all_poly_data)
        print("✅ 随机输入生成完成！")
    else:
        print("\n步骤1：从input文件夹读取输入数据...")
        all_poly_data = read_input_files()
        if all_poly_data is None:
            print("❌ 读取输入数据失败，程序退出")
            return
    
    # 步骤2：执行2D-INTT计算
    print("\n" + "=" * 60)
    print("步骤2：执行2D-INTT计算...")
    
    all_poly_results = []
    verification_results = []
    
    for poly_idx, poly_data in enumerate(all_poly_data):
        poly_num = poly_idx + 1
        # 复制数据以避免修改原始输入
        poly_data_copy = [row[:] for row in poly_data]
        poly_result = perform_2d_intt(poly_data_copy, poly_num)
        all_poly_results.append(poly_result)
    
    # 步骤3：保存2D-INTT输出结果
    print("\n步骤3：保存2D-INTT输出结果...")
    save_output_files(all_poly_results)
    
    # 步骤4：验证2D-INTT结果
    print("\n" + "=" * 60)
    print("步骤4：验证2D-INTT结果...")
    
    total_passed = 0
    for poly_idx in range(len(all_poly_data)):
        poly_num = poly_idx + 1
        is_correct = verify_result(all_poly_results[poly_idx], all_poly_data[poly_idx], poly_num)
        verification_results.append(is_correct)
        if is_correct:
            total_passed += 1
    
    # 打印总体结果
    print("\n" + "=" * 60)
    print("总体验证结果:")
    print(f"  总共验证了 {len(verification_results)} 个poly")
    print(f"  通过验证: {total_passed} 个")
    print(f"  验证失败: {len(verification_results) - total_passed} 个")
    
    if total_passed == len(verification_results):
        print("🎉 恭喜！所有poly的2D-INTT计算结果验证通过！")
    else:
        print("⚠️ 警告：部分poly的2D-INTT计算结果验证失败！")
    
    # 打印详细样本数据
    print("\n" + "=" * 60)
    print("详细样本数据:")
    
    for poly_idx in range(min(2, len(all_poly_data))):  # 只显示前2个poly
        poly_num = poly_idx + 1
        print(f"\nPoly {poly_num}:")
        print(f"  输入样本 (前3行前3列):")
        for i in range(min(3, N1)):
            row = [all_poly_data[poly_idx][i][j] for j in range(min(3, N2))]
            print(f"    行 {i}: {row}")
        
        print(f"  2D-INTT输出样本 (前3行前3列):")
        for i in range(min(3, N1)):
            row = [all_poly_results[poly_idx][i][j] for j in range(min(3, N2))]
            print(f"    行 {i}: {row}")
    

    
    # 总结信息
    print("\n" + "=" * 60)
    print("程序执行完成！")
    print("生成的文件夹:")
    print("  - input/: 包含随机生成的输入数据文件 (4个poly)")
    print("  - output_verify/: 包含2D-INTT的输出结果文件 (4个poly)")

    print("文件命名规则:")
    print("  - 输入: input_poly{01-04}_{00-31}.txt，每个文件64行")
    print("  - 输出: output_verify_poly{01-04}_{00-63}.txt，每个文件32行")
    print("2D-INTT算法: DIF-INTT（is_CTNTT=False）")
    print("=" * 60)

if __name__ == "__main__":
    main()
import os
import scipy.io as sio
import pandas as pd
import numpy as np

# ================= 路径配置 =================
# 你截图里的那个包含了四个文件夹的父目录路径
cwru_root = r'/mnt/e/FD/project/Framework603Light/_0_rawdata/CWRU' 

# 你想要保存输出 CSV 的路径（会自动在里面建4个子文件夹）
output_csv_root = r'/mnt/e/FD/project/Framework603Light/_0_rawdata/CWRU_CSV'
# ============================================

# 我们只用 12k的故障数据 和 48k的正常数据
target_folders = {
    'normal_48k': '0_Normal',
    'fault_12k_de': 'Faults' # 故障数据后续会根据文件名再细分
}

# 创建对应的输出分类文件夹
categories = ['0_Normal', '1_Inner_Race', '2_Outer_Race', '3_Rolling_Element']
for cat in categories:
    os.makedirs(os.path.join(output_csv_root, cat), exist_ok=True)

def extract_and_save(mat_path, save_dir, filename, is_normal=False):
    try:
        mat_dict = sio.loadmat(mat_path)
        # 寻找包含 'DE_time' (驱动端) 的键值
        de_key = next((k for k in mat_dict.keys() if 'DE_time' in k), None)
        
        if de_key:
            data = mat_dict[de_key].flatten()
            
            # 【核心处理】：如果这是正常数据(48kHz)，我们每隔4个点取一个，将其降采样到 12kHz
            if is_normal:
                data = data[::4]  
                
            df = pd.DataFrame(data, columns=['vibration'])
            df.to_csv(os.path.join(save_dir, filename.replace('.mat', '.csv')), index=False)
            print(f"✅ 成功处理: {filename} -> 长度: {len(data)}")
        else:
            print(f"❌ 跳过 {filename}: 未找到驱动端 DE_time 数据")
    except Exception as e:
        print(f"处理 {filename} 时出错: {e}")

# 开始遍历文件夹
for folder in os.listdir(cwru_root):
    if folder not in target_folders:
        continue # 忽略 FE 和 48k_de 文件夹
        
    folder_path = os.path.join(cwru_root, folder)
    is_normal = (folder == 'normal_48k')
    
    for file in os.listdir(folder_path):
        if file.endswith('.mat'):
            mat_path = os.path.join(folder_path, file)
            
            # 决定这个文件该存到哪个分类文件夹里
            if is_normal:
                save_dir = os.path.join(output_csv_root, '0_Normal')
            else:
                # CWRU 的文件名通常带有故障类型，比如 IR(内圈), OR(外圈), B(滚动体/Ball)
                file_lower = file.lower()
                if 'ir' in file_lower:
                    save_dir = os.path.join(output_csv_root, '1_Inner_Race')
                elif 'or' in file_lower:
                    save_dir = os.path.join(output_csv_root, '2_Outer_Race')
                elif 'b' in file_lower:
                    save_dir = os.path.join(output_csv_root, '3_Rolling_Element')
                else:
                    save_dir = os.path.join(output_csv_root, '1_Inner_Race') # 默认兜底（通常不会走到这里）
            
            extract_and_save(mat_path, save_dir, file, is_normal)

print("\n🎉 全部数据转换并分类（且已对齐到 12kHz）完成！")
import os
import shutil
import random

# ================= 配置区 =================
# 1. 替换为你第一步下载下来的真实路径
source_dir = r"D:\A__Projects\BRT_Python\archive/fire_dataset"  # 例如: '/root/.cache/kagglehub/datasets/phylake1337/fire-dataset/versions/1'
# 2. 我们将要生成的标准 YOLO 数据集保存路径
yolo_dataset_dir = "yolo_fire_dataset"

# 划分比例
train_ratio = 0.8
# ==========================================

# 创建 YOLO 目录结构
for split in ['train', 'val']:
    os.makedirs(os.path.join(yolo_dataset_dir, 'images', split), exist_ok=True)
    os.makedirs(os.path.join(yolo_dataset_dir, 'labels', split), exist_ok=True)


def process_images(image_folder, class_id, is_fire):
    """
    处理图片，划分训练/验证集，并生成对应的 txt 标签
    is_fire: True 表示生成框，False 表示生成空文件作为负样本
    """
    images = [f for f in os.listdir(image_folder) if f.endswith(('.png', '.jpg', '.jpeg'))]
    random.shuffle(images)

    split_idx = int(len(images) * train_ratio)
    train_imgs = images[:split_idx]
    val_imgs = images[split_idx:]

    for split_name, img_list in [('train', train_imgs), ('val', val_imgs)]:
        for img_name in img_list:
            # 1. 复制图片到 images 目录
            src_img_path = os.path.join(image_folder, img_name)
            dst_img_path = os.path.join(yolo_dataset_dir, 'images', split_name, img_name)
            shutil.copy(src_img_path, dst_img_path)

            # 2. 生成 YOLO 格式的 label 到 labels 目录
            # YOLO 格式: class_id x_center y_center width height (全部是 0~1 的归一化比例)
            label_name = os.path.splitext(img_name)[0] + '.txt'
            dst_label_path = os.path.join(yolo_dataset_dir, 'labels', split_name, label_name)

            with open(dst_label_path, 'w') as f:
                if is_fire:
                    # 我们生成一个占据中心位置、宽高各占80%的虚拟框代表明火
                    f.write(f"{class_id} 0.5 0.5 0.8 0.8\n")
                else:
                    # 无火图片，写入空文件（YOLO 会自动将其视作 Background 负样本）
                    pass


print("开始处理明火图片 (Positive Samples)...")
# 假设原始文件夹名为 fire_images (请根据实际情况修改)
process_images(os.path.join(source_dir, "fire_images"), class_id=0, is_fire=True)

print("开始处理无火图片 (Negative Samples)...")
# 假设原始文件夹名为 non_fire_images
process_images(os.path.join(source_dir, "non_fire_images"), class_id=0, is_fire=False)

# 3. 自动生成 YOLO 所需的 dataset.yaml 文件
yaml_content = f"""
path: {os.path.abspath(yolo_dataset_dir)} # 数据集绝对路径
train: D:\A__Projects\BRT_Python/archive/images/train # 训练集图片目录
val: D:\A__Projects\BRT_Python/archive/images/val     # 验证集图片目录

# 类别
names:
  0: fire
"""

with open(os.path.join(yolo_dataset_dir, 'dataset.yaml'), 'w') as f:
    f.write(yaml_content.strip())

print(f"\n✅ YOLO 格式数据集构建完成！全部存放在: {os.path.abspath(yolo_dataset_dir)}")
print("✅ dataset.yaml 配置文件已生成！")
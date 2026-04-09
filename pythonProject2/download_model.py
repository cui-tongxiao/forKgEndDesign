"""
下载 chinese-bert-wwm-ext 模型到本地
使用 ModelScope 镜像（国内可直接访问）
"""

import os

# 方法1: 使用 ModelScope（推荐，国内直接可用）
print("=" * 60)
print("方法1: 使用 ModelScope 下载（推荐）")
print("=" * 60)
print("\n请在命令行执行以下命令:\n")
print("pip install modelscope")
print("python -c \"from modelscope import snapshot_download; snapshot_download('ticoAg/chinese-bert-wwm-ext', cache_dir='./models')\"")

print("\n" + "=" * 60)
print("方法2: 使用 HuggingFace 镜像")
print("=" * 60)
print("\n请在 PowerShell 中执行以下命令:\n")
print("$env:HF_ENDPOINT='https://hf-mirror.com'")
print("python -c \"from transformers import BertTokenizer, BertForSequenceClassification; tokenizer = BertTokenizer.from_pretrained('hfl/chinese-bert-wwm-ext'); model = BertForSequenceClassification.from_pretrained('hfl/chinese-bert-wwm-ext', num_labels=2); tokenizer.save_pretrained('./models/chinese-bert-wwm-ext'); model.save_pretrained('./models/chinese-bert-wwm-ext'); print('下载完成!')\"")

print("\n" + "=" * 60)
print("方法3: 手动下载")
print("=" * 60)
print("\n1. 访问: https://hf-mirror.com/hfl/chinese-bert-wwm-ext")
print("2. 点击 'Files and versions' 标签")
print("3. 下载以下文件到 ./models/chinese-bert-wwm-ext/ 目录:")
print("   - config.json")
print("   - pytorch_model.bin")
print("   - vocab.txt")
print("   - tokenizer_config.json")

print("\n" + "=" * 60)
print("方法4: 使用已有缓存")
print("=" * 60)
cache_dir = os.path.expanduser("~/.cache/huggingface/hub")
if os.path.exists(cache_dir):
    print(f"\n检查缓存目录: {cache_dir}")
    try:
        for item in os.listdir(cache_dir):
            if "chinese-bert-wwm" in item.lower():
                print(f"✓ 找到缓存: {item}")
                print(f"  可以直接使用: {os.path.join(cache_dir, item)}")
    except:
        pass
else:
    print("\n未找到 HuggingFace 缓存目录")

print("\n" + "=" * 60)
print("下载完成后，运行训练:")
print("=" * 60)
print("python quick_start.py train --model-name ./models/chinese-bert-wwm-ext")

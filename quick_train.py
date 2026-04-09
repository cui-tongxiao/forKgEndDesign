"""
快速训练脚本 - 简化版
适合快速验证和小规模训练
"""
import json
import sys
from pathlib import Path
from collections import Counter

def check_data():
    """检查数据"""
    annotations_file = Path("D:/code/EndDesign/DeepseekLabel/annotations.json")
    
    if not annotations_file.exists():
        print("❌ 标注文件不存在")
        return False
    
    with open(annotations_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    annotations = data.get('annotations', {})
    
    # 统计
    total_entities = 0
    total_relations = 0
    entity_types = Counter()
    relation_types = Counter()
    
    for ann in annotations.values():
        entities = ann.get('entities', [])
        relations = ann.get('relations', [])
        
        total_entities += len(entities)
        total_relations += len(relations)
        
        for e in entities:
            entity_types[e.get('type', 'unknown')] += 1
        
        for r in relations:
            relation_types[r.get('predicate', 'unknown')] += 1
    
    print("数据统计:")
    print(f"  文件数: {len(annotations)}")
    print(f"  实体总数: {total_entities}")
    print(f"  关系总数: {total_relations}")
    print(f"  实体类型: {len(entity_types)}")
    print(f"  关系类型: {len(relation_types)}")
    print()
    
    print("Top 5 实体类型:")
    for etype, count in entity_types.most_common(5):
        print(f"  {etype}: {count}")
    print()
    
    print("Top 5 关系类型:")
    for rtype, count in relation_types.most_common(5):
        print(f"  {rtype}: {count}")
    print()
    
    return True

def prepare_data():
    """准备训练数据"""
    print("=" * 70)
    print("步骤 1/3: 准备训练数据")
    print("=" * 70)
    print()
    
    import subprocess
    result = subprocess.run([sys.executable, "prepare_training_data.py"], capture_output=True, text=True)
    
    if result.returncode != 0:
        print("❌ 数据准备失败")
        print(result.stderr)
        return False
    
    print(result.stdout)
    return True

def install_dependencies():
    """安装依赖"""
    print("=" * 70)
    print("检查并安装依赖")
    print("=" * 70)
    print()
    
    try:
        import torch
        print("✓ torch 已安装")
    except ImportError:
        print("安装 torch...")
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "torch", "--index-url", "https://download.pytorch.org/whl/cpu"])
    
    try:
        import transformers
        print("✓ transformers 已安装")
    except ImportError:
        print("安装 transformers...")
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "transformers"])
    
    try:
        from sklearn.model_selection import train_test_split
        print("✓ scikit-learn 已安装")
    except ImportError:
        print("安装 scikit-learn...")
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "scikit-learn"])
    
    print()

def main():
    """主函数"""
    print("=" * 70)
    print("知识图谱模型训练 - 快速启动")
    print("=" * 70)
    print()
    
    # 检查数据
    if not check_data():
        return
    
    print("训练流程:")
    print("  1. 准备训练数据（划分训练/验证/测试集）")
    print("  2. 训练实体识别模型")
    print("  3. 训练关系抽取模型")
    print()
    
    response = input("是否继续? (y/n): ")
    if response.lower() != 'y':
        print("取消")
        return
    
    print()
    
    # 安装依赖
    install_dependencies()
    
    # 准备数据
    if not prepare_data():
        return
    
    print()
    print("=" * 70)
    print("数据准备完成！")
    print("=" * 70)
    print()
    print("下一步:")
    print("  1. 安装深度学习依赖:")
    print("     pip install -r requirements_training.txt")
    print()
    print("  2. 训练实体识别模型:")
    print("     python train_ner_model.py")
    print()
    print("  3. 或使用完整训练流程:")
    print("     python start_training.py")
    print()

if __name__ == "__main__":
    main()

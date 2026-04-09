"""
训练启动脚本
一键启动完整的训练流程
"""
import subprocess
import sys
from pathlib import Path
from loguru import logger

def check_requirements():
    """检查依赖"""
    print("检查依赖...")
    required_packages = [
        'torch',
        'transformers',
        'scikit-learn',
        'loguru',
        'tqdm',
        'numpy'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (缺失)")
            missing.append(package)
    
    if missing:
        print()
        print(f"缺少依赖: {', '.join(missing)}")
        print("请运行: pip install " + " ".join(missing))
        return False
    
    return True

def run_step(script_name, description):
    """运行训练步骤"""
    print()
    print("=" * 70)
    print(f"{description}")
    print("=" * 70)
    print()
    
    result = subprocess.run([sys.executable, script_name], capture_output=False)
    
    if result.returncode != 0:
        print(f"\n❌ {description} 失败")
        return False
    
    print(f"\n✓ {description} 完成")
    return True

def main():
    """主函数"""
    print("=" * 70)
    print("知识图谱模型训练 - 完整流程")
    print("=" * 70)
    print()
    
    # 检查依赖
    if not check_requirements():
        return
    
    print()
    print("训练流程:")
    print("  1. 数据准备")
    print("  2. 实体识别模型训练")
    print("  3. 关系抽取模型训练")
    print()
    
    response = input("是否开始训练? (y/n): ")
    if response.lower() != 'y':
        print("取消训练")
        return
    
    # 步骤1: 数据准备
    if not run_step("prepare_training_data.py", "步骤1: 数据准备"):
        return
    
    # 步骤2: 训练实体识别模型
    if not run_step("train_ner_model.py", "步骤2: 实体识别模型训练"):
        return
    
    # 步骤3: 训练关系抽取模型
    # if not run_step("train_re_model.py", "步骤3: 关系抽取模型训练"):
    #     return
    
    print()
    print("=" * 70)
    print("所有训练步骤完成！")
    print("=" * 70)
    print()
    print("模型保存位置:")
    print("  - D:/code/EndDesign/models/best_ner_model.pt")
    print("  - D:/code/EndDesign/models/best_re_model.pt")
    print()
    print("下一步:")
    print("  - 运行 python evaluate_models.py 评估模型")
    print("  - 运行 python deploy_models.py 部署模型")
    print()

if __name__ == "__main__":
    main()

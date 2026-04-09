"""
测试脚本 - 验证DeepSeek标注系统配置

使用方法：
    python test_setup.py
"""

import sys
from pathlib import Path

def test_imports():
    """测试依赖包导入"""
    print("=" * 60)
    print("测试1: 检查依赖包")
    print("=" * 60)
    
    packages = [
        ('aiohttp', 'aiohttp'),
        ('asyncio', 'asyncio'),
        ('dotenv', 'python-dotenv'),
        ('tqdm', 'tqdm'),
        ('loguru', 'loguru'),
        ('tenacity', 'tenacity'),
    ]
    
    missing = []
    for module, package in packages:
        try:
            __import__(module)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - 未安装")
            missing.append(package)
    
    if missing:
        print(f"\n缺少依赖包: {', '.join(missing)}")
        print(f"请运行: pip install {' '.join(missing)}")
        return False
    
    print("\n所有依赖包已安装 ✓")
    return True

def test_config():
    """测试配置文件"""
    print("\n" + "=" * 60)
    print("测试2: 检查配置文件")
    print("=" * 60)
    
    try:
        from config import Config, ENTITY_TYPES, RELATION_TYPES
        
        print(f"✓ 配置文件加载成功")
        print(f"  - 实体类型数: {len(ENTITY_TYPES)}")
        print(f"  - 关系类型数: {len(RELATION_TYPES)}")
        print(f"  - 输入目录: {Config.INPUT_DIR}")
        print(f"  - 输出文件: {Config.OUTPUT_FILE}")
        print(f"  - 最大并发: {Config.MAX_CONCURRENT}")
        
        # 检查输入目录
        if not Config.INPUT_DIR.exists():
            print(f"\n⚠️  输入目录不存在: {Config.INPUT_DIR}")
            print(f"   请在 config.py 中修改 INPUT_DIR 路径")
            return False
        
        # 检查txt文件
        txt_files = list(Config.INPUT_DIR.glob("*.txt"))
        print(f"  - 找到 {len(txt_files)} 个txt文件")
        
        if len(txt_files) == 0:
            print(f"\n⚠️  输入目录中没有txt文件")
            return False
        
        # 检查API密钥
        if not Config.DEEPSEEK_API_KEY or Config.DEEPSEEK_API_KEY == 'your_api_key_here':
            print(f"\n⚠️  未设置API密钥")
            print(f"   请在 .env 文件中设置 DEEPSEEK_API_KEY")
            return False
        
        print(f"  - API密钥: {'*' * 20}{Config.DEEPSEEK_API_KEY[-10:]}")
        
        print("\n配置检查通过 ✓")
        return True
        
    except Exception as e:
        print(f"✗ 配置文件加载失败: {e}")
        return False

def test_models():
    """测试数据模型"""
    print("\n" + "=" * 60)
    print("测试3: 检查数据模型")
    print("=" * 60)
    
    try:
        from models import Entity, Relation, Annotation
        
        # 测试实体
        entity = Entity(text="二叉树", type="树形结构", start=0, end=3)
        print(f"✓ Entity模型: {entity.to_dict()}")
        
        # 测试关系
        relation = Relation(subject="二叉树", predicate="is-a", object="树")
        print(f"✓ Relation模型: {relation.to_dict()}")
        
        # 测试标注
        annotation = Annotation(
            file_name="test.txt",
            text="测试文本",
            entities=[entity],
            relations=[relation]
        )
        print(f"✓ Annotation模型: {annotation.entity_count}实体, {annotation.relation_count}关系")
        
        print("\n数据模型测试通过 ✓")
        return True
        
    except Exception as e:
        print(f"✗ 数据模型测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_client():
    """测试API客户端"""
    print("\n" + "=" * 60)
    print("测试4: 检查API客户端")
    print("=" * 60)
    
    try:
        from client import DeepSeekClient
        from config import Config
        
        client = DeepSeekClient()
        print(f"✓ DeepSeek客户端初始化成功")
        print(f"  - API地址: {client.base_url}")
        print(f"  - 缓存大小: {Config.CACHE_SIZE}")
        
        # 测试提示词构建
        system_prompt = client._build_system_prompt()
        print(f"  - 系统提示词长度: {len(system_prompt)} 字符")
        
        user_prompt = client._build_user_prompt("测试文本")
        print(f"  - 用户提示词长度: {len(user_prompt)} 字符")
        
        print("\nAPI客户端测试通过 ✓")
        return True
        
    except Exception as e:
        print(f"✗ API客户端测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("DeepSeek标注系统 - 配置测试")
    print("=" * 60 + "\n")
    
    results = []
    
    # 运行所有测试
    results.append(("依赖包", test_imports()))
    results.append(("配置文件", test_config()))
    results.append(("数据模型", test_models()))
    results.append(("API客户端", test_client()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name:12s}: {status}")
    
    all_passed = all(r for _, r in results)
    
    if all_passed:
        print("\n" + "=" * 60)
        print("✅ 所有测试通过！系统配置正确")
        print("=" * 60)
        print("\n可以运行以下命令开始标注：")
        print("  python main.py --test          # 测试模式（1个文件）")
        print("  python main.py                 # 正式运行")
        print("  run.bat                        # 使用批处理文件")
        return 0
    else:
        print("\n" + "=" * 60)
        print("❌ 部分测试失败，请检查配置")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())

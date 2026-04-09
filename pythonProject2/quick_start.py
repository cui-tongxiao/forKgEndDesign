"""
Entity Markers BERT 快速启动脚本
一键训练和评估关系抽取模型
"""

import os
import sys
import argparse
from entity_markers_bert import EntityMarkersBERT
from sklearn.model_selection import train_test_split


def check_environment():
    """检查环境和依赖"""
    print("=" * 60)
    print("检查环境...")
    print("=" * 60)
    
    # 检查Python版本
    import sys
    print(f"✓ Python版本: {sys.version.split()[0]}")
    
    # 检查依赖
    try:
        import torch
        print(f"✓ PyTorch版本: {torch.__version__}")
        print(f"✓ CUDA可用: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"  GPU: {torch.cuda.get_device_name(0)}")
    except ImportError:
        print("✗ PyTorch未安装")
        return False
    
    try:
        import transformers
        print(f"✓ Transformers版本: {transformers.__version__}")
    except ImportError:
        print("✗ Transformers未安装")
        return False
    
    try:
        import sklearn
        print(f"✓ Scikit-learn版本: {sklearn.__version__}")
    except ImportError:
        print("✗ Scikit-learn未安装")
        return False
    
    # 检查数据文件
    if not os.path.exists('experimentData/annotations.json'):
        print("✗ 找不到 experimentData/annotations.json")
        return False
    else:
        print("✓ 标注文件存在")
    
    print("\n环境检查通过！\n")
    return True


def train_model(args):
    """训练模型"""
    print("=" * 60)
    print("开始训练 Entity Markers BERT")
    print("=" * 60)
    
    # 初始化模型
    print("\n[1/5] 初始化模型...")
    model = EntityMarkersBERT(
        model_name=args.model_name,
        num_relations=args.num_relations
    )
    print(f"✓ 使用模型: {args.model_name}")
    
    # 准备训练数据
    print("\n[2/5] 准备训练数据...")
    print(f"训练集来源: {args.train_annotations_path}")
    print(f"训练集文本目录: {args.train_text_dir}")
    train_data = model.prepare_data_from_annotations(
        annotations_path=args.train_annotations_path,
        text_dir=args.train_text_dir
    )
    
    if len(train_data) == 0:
        print("✗ 没有找到训练数据！")
        return
    
    print(f"✓ 训练集: {len(train_data)} 样本")
    
    # 准备验证数据
    print("\n[3/5] 准备验证数据...")
    print(f"验证集来源: {args.val_annotations_path}")
    print(f"验证集文本目录: {args.val_text_dir}")
    val_data = model.prepare_data_from_annotations(
        annotations_path=args.val_annotations_path,
        text_dir=args.val_text_dir
    )
    
    if len(val_data) == 0:
        print("⚠ 没有找到验证数据，将从训练集划分")
        # 检查是否所有类别都有足够的样本进行分层划分
        from collections import Counter
        label_counts = Counter([item['label'] for item in train_data])
        min_samples = min(label_counts.values())
        
        # 如果最少的类别样本数>=2，使用分层划分；否则使用随机划分
        if min_samples >= 2:
            train_data, val_data = train_test_split(
                train_data,
                test_size=args.val_split,
                random_state=42,
                stratify=[item['label'] for item in train_data]
            )
            print("✓ 使用分层划分")
        else:
            train_data, val_data = train_test_split(
                train_data,
                test_size=args.val_split,
                random_state=42
            )
            print(f"⚠ 部分类别样本数过少(最少{min_samples}个)，使用随机划分")
        
        print(f"✓ 训练集: {len(train_data)} 样本")
    
    print(f"✓ 验证集: {len(val_data)} 样本")
    
    # 训练
    print("\n[4/5] 开始训练...")
    print(f"  - Batch Size: {args.batch_size}")
    print(f"  - Epochs: {args.epochs}")
    print(f"  - Learning Rate: {args.learning_rate}")
    print(f"  - 输出目录: {args.output_dir}")
    
    model.train(
        train_data=train_data,
        val_data=val_data,
        batch_size=args.batch_size,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        warmup_steps=args.warmup_steps,
        output_dir=args.output_dir
    )
    
    print("\n[5/5] 训练完成！")
    print(f"✓ 模型已保存到: {args.output_dir}")


def test_model(args):
    """测试模型"""
    print("=" * 60)
    print("测试模型")
    print("=" * 60)
    
    # 加载模型
    print("\n加载模型...")
    model = EntityMarkersBERT()
    model.load_model(args.model_dir)
    print(f"✓ 模型加载成功: {args.model_dir}")
    
    # 测试样例
    test_cases = [
        {
            'text': '快速排序是一种高效的排序算法，它使用分治策略。',
            'pairs': [('快速排序', '排序算法'), ('快速排序', '分治策略')]
        },
        {
            'text': '二叉树采用链式存储结构实现。',
            'pairs': [('二叉树', '链式存储结构')]
        },
        {
            'text': '归并排序的时间复杂度为O(nlogn)，优于冒泡排序。',
            'pairs': [('归并排序', 'O(nlogn)'), ('归并排序', '冒泡排序')]
        },
        {
            'text': '栈是一种线性表，遵循后进先出原则。',
            'pairs': [('栈', '线性表')]
        },
        {
            'text': '哈希表使用哈希函数来计算存储位置。',
            'pairs': [('哈希表', '哈希函数')]
        }
    ]
    
    print("\n测试样例:")
    print("-" * 60)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n[样例 {i}]")
        print(f"文本: {case['text']}")
        print(f"实体对:")
        
        results = model.batch_predict(case['text'], case['pairs'])
        
        for result in results:
            print(f"  • ({result['subject']}, {result['object']})")
            print(f"    → 关系: {result['predicate']}")
            print(f"    → 置信度: {result['confidence']:.4f}")


def interactive_mode(args):
    """交互式测试模式"""
    print("=" * 60)
    print("交互式测试模式")
    print("=" * 60)
    
    # 加载模型
    print("\n加载模型...")
    model = EntityMarkersBERT()
    model.load_model(args.model_dir)
    print(f"✓ 模型加载成功")
    print(f"\n可用的关系类型: {', '.join(model.relation_types)}")
    
    print("\n" + "=" * 60)
    print("输入格式: 文本|实体1|实体2")
    print("示例: 快速排序是一种排序算法|快速排序|排序算法")
    print("输入 'quit' 退出")
    print("=" * 60)
    
    while True:
        try:
            user_input = input("\n请输入: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("退出交互模式")
                break
            
            if not user_input:
                continue
            
            parts = user_input.split('|')
            if len(parts) != 3:
                print("✗ 格式错误！请使用: 文本|实体1|实体2")
                continue
            
            text, entity1, entity2 = [p.strip() for p in parts]
            
            # 预测
            relation, confidence = model.predict(text, entity1, entity2)
            
            if relation:
                print(f"\n结果:")
                print(f"  关系: {relation}")
                print(f"  置信度: {confidence:.4f}")
                print(f"  三元组: ({entity1}, {relation}, {entity2})")
            else:
                print("✗ 无法找到实体或预测失败")
        
        except KeyboardInterrupt:
            print("\n\n退出交互模式")
            break
        except Exception as e:
            print(f"✗ 错误: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='Entity Markers BERT 关系抽取工具'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 训练命令
    train_parser = subparsers.add_parser('train', help='训练模型')
    train_parser.add_argument(
        '--model-name',
        default='hfl/chinese-bert-wwm-ext',
        help='预训练模型名称'
    )
    train_parser.add_argument(
        '--train-annotations-path',
        default='output/txt/annotations.json',
        help='训练集标注文件路径'
    )
    train_parser.add_argument(
        '--train-text-dir',
        default='output/txt',
        help='训练集文本文件目录'
    )
    train_parser.add_argument(
        '--val-annotations-path',
        default='experimentData/annotations.json',
        help='验证集标注文件路径'
    )
    train_parser.add_argument(
        '--val-text-dir',
        default='experimentData',
        help='验证集文本文件目录'
    )
    train_parser.add_argument(
        '--output-dir',
        default='./models/entity_markers_bert',
        help='模型输出目录'
    )
    train_parser.add_argument(
        '--num-relations',
        type=int,
        default=28,
        help='关系类型数量'
    )
    train_parser.add_argument(
        '--batch-size',
        type=int,
        default=16,
        help='批次大小'
    )
    train_parser.add_argument(
        '--epochs',
        type=int,
        default=5,
        help='训练轮数'
    )
    train_parser.add_argument(
        '--learning-rate',
        type=float,
        default=2e-5,
        help='学习率'
    )
    train_parser.add_argument(
        '--warmup-steps',
        type=int,
        default=100,
        help='预热步数'
    )
    train_parser.add_argument(
        '--val-split',
        type=float,
        default=0.2,
        help='验证集比例（当验证集标注文件不存在时使用）'
    )
    
    # 测试命令
    test_parser = subparsers.add_parser('test', help='测试模型')
    test_parser.add_argument(
        '--model-dir',
        default='./models/entity_markers_bert',
        help='模型目录'
    )
    
    # 交互命令
    interactive_parser = subparsers.add_parser('interactive', help='交互式测试')
    interactive_parser.add_argument(
        '--model-dir',
        default='./models/entity_markers_bert',
        help='模型目录'
    )
    
    # 检查环境命令
    subparsers.add_parser('check', help='检查环境')
    
    args = parser.parse_args()
    
    if args.command == 'check':
        check_environment()
    
    elif args.command == 'train':
        if not check_environment():
            print("\n环境检查失败，请先安装依赖:")
            print("pip install torch transformers scikit-learn tqdm")
            sys.exit(1)
        train_model(args)
    
    elif args.command == 'test':
        test_model(args)
    
    elif args.command == 'interactive':
        interactive_mode(args)
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()

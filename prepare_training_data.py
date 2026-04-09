"""
知识图谱模型训练主程序
基于标注数据训练实体识别和关系抽取模型
"""
import json
import torch
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
from collections import Counter
from sklearn.model_selection import train_test_split
from loguru import logger

# 配置日志
logger.add("logs/training.log", rotation="500 MB", level="INFO")

class KGDataProcessor:
    """知识图谱数据处理器"""
    
    def __init__(self, annotations_file: str):
        self.annotations_file = Path(annotations_file)
        self.entity_types = set()
        self.relation_types = set()
        self.entity_vocab = {}
        self.relation_vocab = {}
        
    def load_annotations(self) -> Dict:
        """加载标注数据"""
        logger.info(f"加载标注数据: {self.annotations_file}")
        
        with open(self.annotations_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        annotations = data.get('annotations', {})
        logger.info(f"加载了 {len(annotations)} 个文件的标注")
        
        return annotations
    
    def build_vocab(self, annotations: Dict):
        """构建词汇表"""
        logger.info("构建词汇表...")
        
        # 收集所有实体类型和关系类型
        for ann in annotations.values():
            for entity in ann.get('entities', []):
                self.entity_types.add(entity.get('type', 'unknown'))
            
            for relation in ann.get('relations', []):
                self.relation_types.add(relation.get('predicate', 'unknown'))
        
        # 构建实体类型词汇表
        self.entity_vocab = {etype: idx for idx, etype in enumerate(sorted(self.entity_types))}
        self.entity_vocab['<PAD>'] = len(self.entity_vocab)
        self.entity_vocab['<UNK>'] = len(self.entity_vocab)
        
        # 构建关系类型词汇表
        self.relation_vocab = {rtype: idx for idx, rtype in enumerate(sorted(self.relation_types))}
        self.relation_vocab['<PAD>'] = len(self.relation_vocab)
        self.relation_vocab['<UNK>'] = len(self.relation_vocab)
        
        logger.info(f"实体类型数: {len(self.entity_types)}")
        logger.info(f"关系类型数: {len(self.relation_types)}")
        
        return self.entity_vocab, self.relation_vocab
    
    def prepare_training_data(self, annotations: Dict) -> Tuple[List, List]:
        """准备训练数据"""
        logger.info("准备训练数据...")
        
        entity_samples = []
        relation_samples = []
        
        for filename, ann in annotations.items():
            text = ann.get('text', '')
            
            # 实体识别样本
            for entity in ann.get('entities', []):
                entity_samples.append({
                    'text': text,
                    'entity_text': entity.get('text', ''),
                    'entity_type': entity.get('type', 'unknown'),
                    'start': entity.get('start', 0),
                    'end': entity.get('end', 0),
                    'file': filename
                })
            
            # 关系抽取样本
            for relation in ann.get('relations', []):
                relation_samples.append({
                    'text': text,
                    'subject': relation.get('subject', ''),
                    'predicate': relation.get('predicate', 'unknown'),
                    'object': relation.get('object', ''),
                    'file': filename
                })
        
        logger.info(f"实体样本数: {len(entity_samples)}")
        logger.info(f"关系样本数: {len(relation_samples)}")
        
        return entity_samples, relation_samples
    
    def split_data(self, samples: List, test_size: float = 0.2, val_size: float = 0.1):
        """划分训练集、验证集、测试集"""
        logger.info(f"划分数据集 (train/val/test)...")
        
        # 先划分出测试集
        train_val, test = train_test_split(samples, test_size=test_size, random_state=42)
        
        # 再从训练集中划分出验证集
        val_ratio = val_size / (1 - test_size)
        train, val = train_test_split(train_val, test_size=val_ratio, random_state=42)
        
        logger.info(f"训练集: {len(train)}")
        logger.info(f"验证集: {len(val)}")
        logger.info(f"测试集: {len(test)}")
        
        return train, val, test
    
    def save_processed_data(self, output_dir: str):
        """保存处理后的数据"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 加载标注
        annotations = self.load_annotations()
        
        # 构建词汇表
        entity_vocab, relation_vocab = self.build_vocab(annotations)
        
        # 准备训练数据
        entity_samples, relation_samples = self.prepare_training_data(annotations)
        
        # 划分数据集
        entity_train, entity_val, entity_test = self.split_data(entity_samples)
        relation_train, relation_val, relation_test = self.split_data(relation_samples)
        
        # 保存词汇表
        with open(output_path / 'entity_vocab.json', 'w', encoding='utf-8') as f:
            json.dump(entity_vocab, f, ensure_ascii=False, indent=2)
        
        with open(output_path / 'relation_vocab.json', 'w', encoding='utf-8') as f:
            json.dump(relation_vocab, f, ensure_ascii=False, indent=2)
        
        # 保存数据集
        datasets = {
            'entity_train': entity_train,
            'entity_val': entity_val,
            'entity_test': entity_test,
            'relation_train': relation_train,
            'relation_val': relation_val,
            'relation_test': relation_test
        }
        
        for name, data in datasets.items():
            with open(output_path / f'{name}.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        # 保存统计信息
        stats = {
            'total_files': len(annotations),
            'entity_types': len(entity_vocab) - 2,  # 减去PAD和UNK
            'relation_types': len(relation_vocab) - 2,
            'entity_samples': {
                'train': len(entity_train),
                'val': len(entity_val),
                'test': len(entity_test),
                'total': len(entity_samples)
            },
            'relation_samples': {
                'train': len(relation_train),
                'val': len(relation_val),
                'test': len(relation_test),
                'total': len(relation_samples)
            }
        }
        
        with open(output_path / 'stats.json', 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        logger.info(f"数据已保存到: {output_path}")
        logger.info(f"统计信息: {stats}")
        
        return stats


def main():
    """主函数"""
    print("=" * 70)
    print("知识图谱模型训练 - 数据准备")
    print("=" * 70)
    print()
    
    # 配置
    annotations_file = "D:/code/EndDesign/DeepseekLabel/annotations.json"
    output_dir = "D:/code/EndDesign/training_data"
    
    # 检查标注文件
    if not Path(annotations_file).exists():
        print(f"❌ 标注文件不存在: {annotations_file}")
        return
    
    print(f"标注文件: {annotations_file}")
    print(f"输出目录: {output_dir}")
    print()
    
    # 处理数据
    processor = KGDataProcessor(annotations_file)
    stats = processor.save_processed_data(output_dir)
    
    print()
    print("=" * 70)
    print("数据准备完成！")
    print("=" * 70)
    print()
    print("数据统计:")
    print(f"  文件数: {stats['total_files']}")
    print(f"  实体类型: {stats['entity_types']}")
    print(f"  关系类型: {stats['relation_types']}")
    print()
    print("实体识别数据集:")
    print(f"  训练集: {stats['entity_samples']['train']}")
    print(f"  验证集: {stats['entity_samples']['val']}")
    print(f"  测试集: {stats['entity_samples']['test']}")
    print()
    print("关系抽取数据集:")
    print(f"  训练集: {stats['relation_samples']['train']}")
    print(f"  验证集: {stats['relation_samples']['val']}")
    print(f"  测试集: {stats['relation_samples']['test']}")
    print()
    print("下一步:")
    print("  1. 查看 training_data/ 目录中的数据")
    print("  2. 运行 python train_ner_model.py 训练实体识别模型")
    print("  3. 运行 python train_re_model.py 训练关系抽取模型")
    print()


if __name__ == "__main__":
    main()

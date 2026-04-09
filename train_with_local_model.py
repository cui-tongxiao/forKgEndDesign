"""
使用本地模型训练知识图谱
整合现有资源，基于高质量标注数据训练
"""
import os
import sys
import json
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from transformers import BertTokenizer, BertForSequenceClassification, get_linear_schedule_with_warmup
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_fscore_support, classification_report
from tqdm import tqdm
from pathlib import Path
from collections import Counter
from loguru import logger

# 配置日志
logger.add("logs/training.log", rotation="500 MB", level="INFO")


class RelationDataset(Dataset):
    """关系抽取数据集"""
    
    def __init__(self, samples, tokenizer, max_length=256):
        self.samples = samples
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        sample = self.samples[idx]
        
        # 构造输入文本：[CLS] 主体 [SEP] 客体 [SEP] 上下文
        text = f"{sample['subject']} [SEP] {sample['object']} [SEP] {sample['context']}"
        
        # 编码
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].squeeze(0),
            'attention_mask': encoding['attention_mask'].squeeze(0),
            'label': sample['label']
        }


class KGTrainer:
    """知识图谱训练器"""
    
    def __init__(self, model_path, num_relations, device=None):
        self.device = device or torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        logger.info(f"加载本地模型: {model_path}")
        self.tokenizer = BertTokenizer.from_pretrained(model_path)
        self.model = BertForSequenceClassification.from_pretrained(
            model_path,
            num_labels=num_relations,
            ignore_mismatched_sizes=True
        )
        self.model.to(self.device)
        
        self.relation_types = []
        self.relation_to_id = {}
        self.id_to_relation = {}
        
        logger.info(f"模型已加载到设备: {self.device}")
    
    def prepare_data_from_annotations(self, annotations_path, text_dir):
        """从annotations.json准备训练数据"""
        logger.info(f"加载标注数据: {annotations_path}")
        logger.info(f"文本目录: {text_dir}")
        
        with open(annotations_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        annotations = data.get('annotations', {})
        logger.info(f"加载了 {len(annotations)} 个文件的标注")
        
        # 构建关系类型映射
        all_relations = set()
        for ann in annotations.values():
            for rel in ann.get('relations', []):
                all_relations.add(rel['predicate'])
        
        self.relation_types = sorted(list(all_relations))
        self.relation_to_id = {rel: idx for idx, rel in enumerate(self.relation_types)}
        self.id_to_relation = {idx: rel for rel, idx in self.relation_to_id.items()}
        
        logger.info(f"发现 {len(self.relation_types)} 种关系类型")
        for rel in self.relation_types:
            logger.info(f"  - {rel}")
        
        # 准备训练样本
        samples = []
        skipped_files = 0
        
        for filename, ann in annotations.items():
            # 从文本目录读取原始文本
            text_path = Path(text_dir) / filename
            if not text_path.exists():
                skipped_files += 1
                continue
            
            with open(text_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            if len(text) < 10:  # 跳过太短的文本
                skipped_files += 1
                continue
            
            # 为每个关系创建训练样本
            for rel in ann.get('relations', []):
                subject = rel['subject']
                object_ = rel['object']
                predicate = rel['predicate']
                
                # 提取包含两个实体的上下文
                subj_pos = text.find(subject)
                obj_pos = text.find(object_)
                
                if subj_pos == -1 or obj_pos == -1:
                    # 如果找不到精确匹配，使用整个文本的前256个字符作为上下文
                    context = text[:256]
                else:
                    # 提取上下文（前后各100字符）
                    start = max(0, min(subj_pos, obj_pos) - 100)
                    end = min(len(text), max(subj_pos + len(subject), obj_pos + len(object_)) + 100)
                    context = text[start:end]
                
                samples.append({
                    'subject': subject,
                    'object': object_,
                    'context': context,
                    'label': self.relation_to_id[predicate],
                    'predicate': predicate,
                    'file': filename
                })
        
        logger.info(f"准备了 {len(samples)} 个训练样本")
        if skipped_files > 0:
            logger.warning(f"跳过了 {skipped_files} 个文件（文本不存在或太短）")
        
        # 统计每个关系的样本数
        label_counts = Counter([s['label'] for s in samples])
        logger.info("各关系类型样本数:")
        for label_id, count in sorted(label_counts.items(), key=lambda x: x[1], reverse=True):
            rel_name = self.id_to_relation[label_id]
            logger.info(f"  {rel_name}: {count}")
        
        return samples
    
    def train(self, train_data, val_data, batch_size=16, epochs=5, learning_rate=2e-5, output_dir='./models/kg_model'):
        """训练模型"""
        logger.info("开始训练...")
        
        # 创建数据加载器
        train_dataset = RelationDataset(train_data, self.tokenizer)
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        
        val_dataset = RelationDataset(val_data, self.tokenizer)
        val_loader = DataLoader(val_dataset, batch_size=batch_size)
        
        # 优化器和学习率调度
        optimizer = AdamW(self.model.parameters(), lr=learning_rate)
        total_steps = len(train_loader) * epochs
        scheduler = get_linear_schedule_with_warmup(
            optimizer,
            num_warmup_steps=100,
            num_training_steps=total_steps
        )
        
        # 训练循环
        best_f1 = 0
        
        for epoch in range(epochs):
            logger.info(f"\nEpoch {epoch + 1}/{epochs}")
            
            # 训练
            self.model.train()
            train_loss = 0
            train_preds = []
            train_labels = []
            
            progress_bar = tqdm(train_loader, desc='Training')
            for batch in progress_bar:
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['label'].to(self.device)
                
                # 前向传播
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    labels=labels
                )
                
                loss = outputs.loss
                logits = outputs.logits
                
                # 反向传播
                optimizer.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                
                # 记录
                train_loss += loss.item()
                preds = torch.argmax(logits, dim=1)
                train_preds.extend(preds.cpu().numpy())
                train_labels.extend(labels.cpu().numpy())
                
                progress_bar.set_postfix({'loss': loss.item()})
            
            # 计算训练指标
            avg_train_loss = train_loss / len(train_loader)
            train_p, train_r, train_f1, _ = precision_recall_fscore_support(
                train_labels, train_preds, average='weighted', zero_division=0
            )
            
            logger.info(f"训练 - Loss: {avg_train_loss:.4f}, P: {train_p:.4f}, R: {train_r:.4f}, F1: {train_f1:.4f}")
            
            # 验证
            val_metrics = self.evaluate(val_loader)
            logger.info(f"验证 - P: {val_metrics['precision']:.4f}, R: {val_metrics['recall']:.4f}, F1: {val_metrics['f1']:.4f}")
            
            # 保存最佳模型
            if val_metrics['f1'] > best_f1:
                best_f1 = val_metrics['f1']
                self.save_model(output_dir)
                logger.info(f"[BEST] 保存最佳模型 (F1: {best_f1:.4f})")
        
        logger.info(f"训练完成！最佳F1: {best_f1:.4f}")
        return best_f1
    
    def evaluate(self, data_loader):
        """评估模型"""
        self.model.eval()
        all_preds = []
        all_labels = []
        
        with torch.no_grad():
            for batch in data_loader:
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['label'].to(self.device)
                
                outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
                logits = outputs.logits
                preds = torch.argmax(logits, dim=1)
                
                all_preds.extend(preds.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        precision, recall, f1, _ = precision_recall_fscore_support(
            all_labels, all_preds, average='weighted', zero_division=0
        )
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': f1
        }
    
    def save_model(self, output_dir):
        """保存模型"""
        os.makedirs(output_dir, exist_ok=True)
        
        self.model.save_pretrained(output_dir)
        self.tokenizer.save_pretrained(output_dir)
        
        # 保存关系映射
        mapping = {
            'relation_types': self.relation_types,
            'relation_to_id': self.relation_to_id,
            'id_to_relation': self.id_to_relation
        }
        with open(os.path.join(output_dir, 'relation_mapping.json'), 'w', encoding='utf-8') as f:
            json.dump(mapping, f, ensure_ascii=False, indent=2)
        
        logger.info(f"模型已保存到: {output_dir}")


def main():
    """主函数"""
    print("=" * 70)
    print("知识图谱模型训练 - 使用本地模型")
    print("=" * 70)
    print()
    
    # 配置
    LOCAL_MODEL_PATH = "D:/code/EndDesign/pythonProject2/models/chinese-bert-wwm-ext"
    ANNOTATIONS_PATH = "D:/code/EndDesign/DeepseekLabel/annotations.json"
    TEXT_DIR = "D:/code/EndDesign/pythonProject2/output/txt"
    OUTPUT_DIR = "D:/code/EndDesign/models/kg_relation_model"
    
    # 检查文件
    if not os.path.exists(LOCAL_MODEL_PATH):
        print(f"❌ 本地模型不存在: {LOCAL_MODEL_PATH}")
        return
    
    if not os.path.exists(ANNOTATIONS_PATH):
        print(f"❌ 标注文件不存在: {ANNOTATIONS_PATH}")
        return
    
    print(f"[OK] 本地模型: {LOCAL_MODEL_PATH}")
    print(f"[OK] 标注文件: {ANNOTATIONS_PATH}")
    print(f"[OK] 文本目录: {TEXT_DIR}")
    print(f"[OK] 输出目录: {OUTPUT_DIR}")
    print()
    
    # 创建输出目录
    Path(OUTPUT_DIR).parent.mkdir(parents=True, exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    # 初始化训练器
    print("初始化训练器...")
    trainer = KGTrainer(
        model_path=LOCAL_MODEL_PATH,
        num_relations=20  # 预估，会自动调整
    )
    
    # 准备数据
    print("\n准备训练数据...")
    all_samples = trainer.prepare_data_from_annotations(ANNOTATIONS_PATH, TEXT_DIR)
    
    if len(all_samples) == 0:
        print("❌ 没有找到训练样本")
        return
    
    # 重新初始化模型（使用正确的关系数量）
    print(f"\n重新初始化模型（关系类型数: {len(trainer.relation_types)}）...")
    trainer = KGTrainer(
        model_path=LOCAL_MODEL_PATH,
        num_relations=len(trainer.relation_types)
    )
    trainer.relation_types = trainer.relation_types
    trainer.relation_to_id = trainer.relation_to_id
    trainer.id_to_relation = trainer.id_to_relation
    
    # 重新准备数据（使用新的trainer）
    all_samples = trainer.prepare_data_from_annotations(ANNOTATIONS_PATH, TEXT_DIR)
    
    # 划分训练集和验证集
    print("\n划分数据集...")
    
    # 检查是否有足够的样本进行分层划分
    label_counts = Counter([s['label'] for s in all_samples])
    min_samples = min(label_counts.values())
    
    if min_samples >= 2:
        # 可以进行分层划分
        train_samples, val_samples = train_test_split(
            all_samples,
            test_size=0.2,
            random_state=42,
            stratify=[s['label'] for s in all_samples]
        )
    else:
        # 样本太少，不进行分层划分
        logger.warning(f"某些类别样本数少于2，不进行分层划分")
        train_samples, val_samples = train_test_split(
            all_samples,
            test_size=0.2,
            random_state=42
        )
    
    print(f"训练集: {len(train_samples)} 样本")
    print(f"验证集: {len(val_samples)} 样本")
    print()
    
    # 训练
    print("开始训练...")
    print("=" * 70)
    best_f1 = trainer.train(
        train_data=train_samples,
        val_data=val_samples,
        batch_size=16,
        epochs=5,
        learning_rate=2e-5,
        output_dir=OUTPUT_DIR
    )
    
    print()
    print("=" * 70)
    print(f"训练完成！最佳F1分数: {best_f1:.4f}")
    print("=" * 70)
    print()
    print(f"模型已保存到: {OUTPUT_DIR}")
    print()
    print("下一步:")
    print("  1. 使用模型进行预测")
    print("  2. 构建知识图谱")
    print("  3. 部署到生产环境")
    print()


if __name__ == "__main__":
    main()

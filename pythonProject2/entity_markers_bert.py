"""
Entity Markers BERT 关系抽取实现
基于 hfl/chinese-bert-wwm-ext 模型
适用于数据结构知识图谱构建
"""

import os
import json
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from transformers import (
    BertTokenizer, 
    BertForSequenceClassification,
    get_linear_schedule_with_warmup
)
from sklearn.metrics import precision_recall_fscore_support, classification_report
from tqdm import tqdm
import numpy as np


class RelationDataset(Dataset):
    """关系抽取数据集"""
    
    def __init__(self, data, tokenizer, max_length=256):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        
        # 构造带实体标记的文本
        marked_text = self._add_entity_markers(
            item['text'],
            item['subject'],
            item['object'],
            item['subject_start'],
            item['object_start']
        )
        
        # 编码
        encoding = self.tokenizer(
            marked_text,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].squeeze(0),
            'attention_mask': encoding['attention_mask'].squeeze(0),
            'label': item['label']
        }
    
    def _add_entity_markers(self, text, subject, object_, subj_start, obj_start):
        """添加实体标记"""
        # 确定实体顺序
        if subj_start < obj_start:
            # subject在前
            marked = (
                text[:subj_start] +
                '[E1] ' + subject + ' [/E1] ' +
                text[subj_start + len(subject):obj_start] +
                '[E2] ' + object_ + ' [/E2] ' +
                text[obj_start + len(object_):]
            )
        else:
            # object在前
            marked = (
                text[:obj_start] +
                '[E2] ' + object_ + ' [/E2] ' +
                text[obj_start + len(object_):subj_start] +
                '[E1] ' + subject + ' [/E1] ' +
                text[subj_start + len(subject):]
            )
        
        return marked


class EntityMarkersBERT:
    """Entity Markers BERT 关系抽取器"""
    
    def __init__(
        self,
        model_name='hfl/chinese-bert-wwm-ext',
        num_relations=28,
        device=None
    ):
        self.device = device or torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # 加载tokenizer和模型
        self.tokenizer = BertTokenizer.from_pretrained(model_name)
        self.model = BertForSequenceClassification.from_pretrained(
            model_name,
            num_labels=num_relations,
            ignore_mismatched_sizes=True
        )
        
        # 添加特殊标记
        special_tokens = ['[E1]', '[/E1]', '[E2]', '[/E2]']
        num_added = self.tokenizer.add_special_tokens({
            'additional_special_tokens': special_tokens
        })
        
        # 调整模型嵌入层大小
        if num_added > 0:
            self.model.resize_token_embeddings(len(self.tokenizer))
        
        self.model.to(self.device)
        
        # 关系类型映射
        self.relation_types = []
        self.relation_to_id = {}
        self.id_to_relation = {}
    
    def prepare_data_from_annotations(self, annotations_path, text_dir):
        """从annotations.json准备训练数据"""
        with open(annotations_path, 'r', encoding='utf-8') as f:
            annotations = json.load(f)
        
        # 构建关系类型映射
        all_relations = set()
        for filename, data in annotations['annotations'].items():
            for rel in data['relations']:
                all_relations.add(rel['predicate'])
        
        self.relation_types = sorted(list(all_relations))
        self.relation_to_id = {rel: idx for idx, rel in enumerate(self.relation_types)}
        self.id_to_relation = {idx: rel for rel, idx in self.relation_to_id.items()}
        
        print(f"发现 {len(self.relation_types)} 种关系类型:")
        for rel in self.relation_types:
            print(f"  - {rel}")
        
        # 准备训练样本
        train_data = []
        
        for filename, data in annotations['annotations'].items():
            # 读取文本
            text_path = os.path.join(text_dir, filename)
            if not os.path.exists(text_path):
                print(f"警告: 找不到文件 {text_path}")
                continue
            
            with open(text_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            # 构建实体位置索引
            entities = {e['text']: e for e in data['entities']}
            
            # 为每个关系创建训练样本
            for rel in data['relations']:
                subject = rel['subject']
                object_ = rel['object']
                predicate = rel['predicate']
                
                # 查找实体在文本中的位置
                subj_start = text.find(subject)
                obj_start = text.find(object_)
                
                if subj_start == -1 or obj_start == -1:
                    continue
                
                # 提取包含两个实体的上下文（前后各100字符）
                context_start = max(0, min(subj_start, obj_start) - 100)
                context_end = min(len(text), max(subj_start + len(subject), 
                                                 obj_start + len(object_)) + 100)
                context = text[context_start:context_end]
                
                # 调整实体位置
                subj_pos = subj_start - context_start
                obj_pos = obj_start - context_start
                
                train_data.append({
                    'text': context,
                    'subject': subject,
                    'object': object_,
                    'subject_start': subj_pos,
                    'object_start': obj_pos,
                    'label': self.relation_to_id[predicate],
                    'predicate': predicate
                })
        
        print(f"\n准备了 {len(train_data)} 个训练样本")
        
        # 统计每个关系的样本数
        from collections import Counter
        label_counts = Counter([item['label'] for item in train_data])
        print("\n各关系类型样本数:")
        for label_id, count in sorted(label_counts.items(), key=lambda x: x[1], reverse=True):
            rel_name = self.id_to_relation[label_id]
            print(f"  {rel_name}: {count}")
        
        return train_data
    
    def train(
        self,
        train_data,
        val_data=None,
        batch_size=16,
        epochs=5,
        learning_rate=2e-5,
        warmup_steps=100,
        output_dir='./models/entity_markers_bert'
    ):
        """训练模型"""
        # 创建数据加载器
        train_dataset = RelationDataset(train_data, self.tokenizer)
        train_loader = DataLoader(
            train_dataset,
            batch_size=batch_size,
            shuffle=True
        )
        
        if val_data:
            val_dataset = RelationDataset(val_data, self.tokenizer)
            val_loader = DataLoader(val_dataset, batch_size=batch_size)
        
        # 优化器和学习率调度
        optimizer = AdamW(self.model.parameters(), lr=learning_rate)
        total_steps = len(train_loader) * epochs
        scheduler = get_linear_schedule_with_warmup(
            optimizer,
            num_warmup_steps=warmup_steps,
            num_training_steps=total_steps
        )
        
        # 训练循环
        best_f1 = 0
        for epoch in range(epochs):
            print(f"\n{'='*60}")
            print(f"Epoch {epoch + 1}/{epochs}")
            print(f"{'='*60}")
            
            # 训练
            self.model.train()
            train_loss = 0
            train_preds = []
            train_labels = []
            
            progress_bar = tqdm(train_loader, desc='Training')
            for batch in progress_bar:
                # 移动到设备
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
            
            print(f"\n训练结果:")
            print(f"  Loss: {avg_train_loss:.4f}")
            print(f"  Precision: {train_p:.4f}")
            print(f"  Recall: {train_r:.4f}")
            print(f"  F1: {train_f1:.4f}")
            
            # 验证
            if val_data:
                val_metrics = self.evaluate(val_loader)
                print(f"\n验证结果:")
                print(f"  Precision: {val_metrics['precision']:.4f}")
                print(f"  Recall: {val_metrics['recall']:.4f}")
                print(f"  F1: {val_metrics['f1']:.4f}")
                
                # 保存最佳模型
                if val_metrics['f1'] > best_f1:
                    best_f1 = val_metrics['f1']
                    self.save_model(output_dir)
                    print(f"  ✓ 保存最佳模型 (F1: {best_f1:.4f})")
        
        # 如果没有验证集，保存最后的模型
        if not val_data:
            self.save_model(output_dir)
            print(f"\n✓ 模型已保存到 {output_dir}")
    
    def evaluate(self, data_loader):
        """评估模型"""
        self.model.eval()
        all_preds = []
        all_labels = []
        
        with torch.no_grad():
            for batch in tqdm(data_loader, desc='Evaluating'):
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['label'].to(self.device)
                
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask
                )
                
                logits = outputs.logits
                preds = torch.argmax(logits, dim=1)
                
                all_preds.extend(preds.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        # 计算指标
        precision, recall, f1, _ = precision_recall_fscore_support(
            all_labels, all_preds, average='weighted', zero_division=0
        )
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'predictions': all_preds,
            'labels': all_labels
        }
    
    def predict(self, text, subject, object_):
        """预测单个样本的关系"""
        self.model.eval()
        
        # 查找实体位置
        subj_start = text.find(subject)
        obj_start = text.find(object_)
        
        if subj_start == -1 or obj_start == -1:
            return None, 0.0
        
        # 添加实体标记
        if subj_start < obj_start:
            marked_text = (
                text[:subj_start] +
                '[E1] ' + subject + ' [/E1] ' +
                text[subj_start + len(subject):obj_start] +
                '[E2] ' + object_ + ' [/E2] ' +
                text[obj_start + len(object_):]
            )
        else:
            marked_text = (
                text[:obj_start] +
                '[E2] ' + object_ + ' [/E2] ' +
                text[obj_start + len(object_):subj_start] +
                '[E1] ' + subject + ' [/E1] ' +
                text[subj_start + len(subject):]
            )
        
        # 编码
        encoding = self.tokenizer(
            marked_text,
            max_length=256,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self.device)
        
        # 预测
        with torch.no_grad():
            outputs = self.model(
                input_ids=input_ids,
                attention_mask=attention_mask
            )
            logits = outputs.logits
            probs = torch.softmax(logits, dim=1)
            pred_id = torch.argmax(probs, dim=1).item()
            confidence = probs[0][pred_id].item()
        
        relation = self.id_to_relation.get(pred_id, 'unknown')
        
        return relation, confidence
    
    def batch_predict(self, text, entity_pairs):
        """批量预测多个实体对的关系"""
        results = []
        
        for subject, object_ in entity_pairs:
            relation, confidence = self.predict(text, subject, object_)
            if relation:
                results.append({
                    'subject': subject,
                    'predicate': relation,
                    'object': object_,
                    'confidence': confidence
                })
        
        return results
    
    def save_model(self, output_dir):
        """保存模型"""
        os.makedirs(output_dir, exist_ok=True)
        
        # 保存模型和tokenizer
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
    
    def load_model(self, model_dir):
        """加载模型"""
        self.model = BertForSequenceClassification.from_pretrained(model_dir)
        self.tokenizer = BertTokenizer.from_pretrained(model_dir)
        self.model.to(self.device)
        
        # 加载关系映射
        with open(os.path.join(model_dir, 'relation_mapping.json'), 'r', encoding='utf-8') as f:
            mapping = json.load(f)
            self.relation_types = mapping['relation_types']
            self.relation_to_id = mapping['relation_to_id']
            self.id_to_relation = {int(k): v for k, v in mapping['id_to_relation'].items()}


def main():
    """主函数：训练和评估"""
    
    # 配置
    ANNOTATIONS_PATH = 'experimentData/annotations.json'
    TEXT_DIR = 'experimentData'
    OUTPUT_DIR = './models/entity_markers_bert'
    
    # 初始化模型
    print("初始化 Entity Markers BERT 模型...")
    model = EntityMarkersBERT(
        model_name='hfl/chinese-bert-wwm-ext',
        num_relations=28
    )
    
    # 准备数据
    print("\n准备训练数据...")
    train_data = model.prepare_data_from_annotations(ANNOTATIONS_PATH, TEXT_DIR)
    
    # 划分训练集和验证集（80/20）
    from sklearn.model_selection import train_test_split
    train_data, val_data = train_test_split(
        train_data,
        test_size=0.2,
        random_state=42,
        stratify=[item['label'] for item in train_data]
    )
    
    print(f"\n训练集: {len(train_data)} 样本")
    print(f"验证集: {len(val_data)} 样本")
    
    # 训练
    print("\n开始训练...")
    model.train(
        train_data=train_data,
        val_data=val_data,
        batch_size=16,
        epochs=5,
        learning_rate=2e-5,
        output_dir=OUTPUT_DIR
    )
    
    print("\n训练完成！")
    
    # 测试预测
    print("\n测试预测...")
    test_text = "快速排序是一种高效的排序算法，它使用分治策略。"
    relation, confidence = model.predict(test_text, "快速排序", "排序算法")
    print(f"文本: {test_text}")
    print(f"实体对: (快速排序, 排序算法)")
    print(f"预测关系: {relation} (置信度: {confidence:.4f})")


if __name__ == '__main__':
    main()

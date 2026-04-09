"""
实体识别模型训练脚本
基于BERT的命名实体识别
"""
import json
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import BertTokenizer, BertModel, get_linear_schedule_with_warmup
from torch.optim import AdamW
from pathlib import Path
from tqdm import tqdm
import numpy as np
from loguru import logger
from training_config import TrainingConfig

# 配置日志
logger.add(TrainingConfig.LOG_DIR / "ner_training.log", rotation="500 MB", level="INFO")


class NERDataset(Dataset):
    """实体识别数据集"""
    
    def __init__(self, samples, tokenizer, entity_vocab, max_length=512):
        self.samples = samples
        self.tokenizer = tokenizer
        self.entity_vocab = entity_vocab
        self.max_length = max_length
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        sample = self.samples[idx]
        text = sample['text']
        entity_type = sample['entity_type']
        
        # Tokenize
        encoding = self.tokenizer(
            text,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        
        # 获取标签
        label = self.entity_vocab.get(entity_type, self.entity_vocab['<UNK>'])
        
        return {
            'input_ids': encoding['input_ids'].squeeze(),
            'attention_mask': encoding['attention_mask'].squeeze(),
            'labels': torch.tensor(label, dtype=torch.long)
        }


class BERTForNER(nn.Module):
    """基于BERT的实体识别模型"""
    
    def __init__(self, num_labels, dropout=0.1):
        super().__init__()
        self.bert = BertModel.from_pretrained(TrainingConfig.BERT_MODEL)
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(TrainingConfig.NER_HIDDEN_SIZE, num_labels)
    
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled_output = outputs.pooler_output
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return logits


class NERTrainer:
    """实体识别训练器"""
    
    def __init__(self, model, train_loader, val_loader, entity_vocab):
        self.model = model
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.entity_vocab = entity_vocab
        self.device = TrainingConfig.DEVICE
        
        # 优化器
        self.optimizer = AdamW(
            model.parameters(),
            lr=TrainingConfig.LEARNING_RATE,
            eps=TrainingConfig.ADAM_EPSILON,
            weight_decay=TrainingConfig.WEIGHT_DECAY
        )
        
        # 学习率调度器
        total_steps = len(train_loader) * TrainingConfig.NUM_EPOCHS
        self.scheduler = get_linear_schedule_with_warmup(
            self.optimizer,
            num_warmup_steps=TrainingConfig.WARMUP_STEPS,
            num_training_steps=total_steps
        )
        
        # 损失函数
        self.criterion = nn.CrossEntropyLoss()
        
        # 移动模型到设备
        self.model.to(self.device)
        
        logger.info(f"训练器初始化完成，设备: {self.device}")
    
    def train_epoch(self):
        """训练一个epoch"""
        self.model.train()
        total_loss = 0
        correct = 0
        total = 0
        
        progress_bar = tqdm(self.train_loader, desc="Training")
        
        for batch in progress_bar:
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = batch['labels'].to(self.device)
            
            # 前向传播
            logits = self.model(input_ids, attention_mask)
            loss = self.criterion(logits, labels)
            
            # 反向传播
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), TrainingConfig.MAX_GRAD_NORM)
            
            self.optimizer.step()
            self.scheduler.step()
            self.optimizer.zero_grad()
            
            # 统计
            total_loss += loss.item()
            predictions = torch.argmax(logits, dim=1)
            correct += (predictions == labels).sum().item()
            total += labels.size(0)
            
            # 更新进度条
            progress_bar.set_postfix({
                'loss': f'{loss.item():.4f}',
                'acc': f'{correct/total:.4f}'
            })
        
        avg_loss = total_loss / len(self.train_loader)
        accuracy = correct / total
        
        return avg_loss, accuracy
    
    def evaluate(self):
        """评估模型"""
        self.model.eval()
        total_loss = 0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for batch in tqdm(self.val_loader, desc="Evaluating"):
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['labels'].to(self.device)
                
                logits = self.model(input_ids, attention_mask)
                loss = self.criterion(logits, labels)
                
                total_loss += loss.item()
                predictions = torch.argmax(logits, dim=1)
                correct += (predictions == labels).sum().item()
                total += labels.size(0)
        
        avg_loss = total_loss / len(self.val_loader)
        accuracy = correct / total
        
        return avg_loss, accuracy
    
    def train(self):
        """完整训练流程"""
        logger.info("开始训练...")
        
        best_val_acc = 0
        patience_counter = 0
        
        for epoch in range(TrainingConfig.NUM_EPOCHS):
            logger.info(f"\nEpoch {epoch + 1}/{TrainingConfig.NUM_EPOCHS}")
            
            # 训练
            train_loss, train_acc = self.train_epoch()
            logger.info(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}")
            
            # 验证
            val_loss, val_acc = self.evaluate()
            logger.info(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}")
            
            # 保存最佳模型
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                patience_counter = 0
                self.save_model('best_ner_model.pt')
                logger.info(f"保存最佳模型，验证准确率: {val_acc:.4f}")
            else:
                patience_counter += 1
            
            # 早停
            if patience_counter >= TrainingConfig.EARLY_STOPPING_PATIENCE:
                logger.info(f"早停触发，最佳验证准确率: {best_val_acc:.4f}")
                break
        
        logger.info("训练完成！")
        return best_val_acc
    
    def save_model(self, filename):
        """保存模型"""
        save_path = TrainingConfig.MODEL_DIR / filename
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'entity_vocab': self.entity_vocab
        }, save_path)
        logger.info(f"模型已保存: {save_path}")


def main():
    """主函数"""
    print("=" * 70)
    print("实体识别模型训练")
    print("=" * 70)
    print()
    
    # 创建目录
    TrainingConfig.create_dirs()
    
    # 加载数据
    print("加载数据...")
    with open(TrainingConfig.DATA_DIR / 'entity_train.json', 'r', encoding='utf-8') as f:
        train_samples = json.load(f)
    
    with open(TrainingConfig.DATA_DIR / 'entity_val.json', 'r', encoding='utf-8') as f:
        val_samples = json.load(f)
    
    with open(TrainingConfig.DATA_DIR / 'entity_vocab.json', 'r', encoding='utf-8') as f:
        entity_vocab = json.load(f)
    
    print(f"训练样本: {len(train_samples)}")
    print(f"验证样本: {len(val_samples)}")
    print(f"实体类型: {len(entity_vocab) - 2}")
    print()
    
    # 加载tokenizer
    print("加载BERT tokenizer...")
    tokenizer = BertTokenizer.from_pretrained(TrainingConfig.BERT_MODEL)
    
    # 创建数据集
    print("创建数据集...")
    train_dataset = NERDataset(train_samples, tokenizer, entity_vocab)
    val_dataset = NERDataset(val_samples, tokenizer, entity_vocab)
    
    train_loader = DataLoader(train_dataset, batch_size=TrainingConfig.BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=TrainingConfig.BATCH_SIZE)
    
    # 创建模型
    print("创建模型...")
    model = BERTForNER(num_labels=len(entity_vocab))
    
    print(f"模型参数: {sum(p.numel() for p in model.parameters()):,}")
    print(f"设备: {TrainingConfig.DEVICE}")
    print()
    
    # 训练
    trainer = NERTrainer(model, train_loader, val_loader, entity_vocab)
    best_acc = trainer.train()
    
    print()
    print("=" * 70)
    print(f"训练完成！最佳验证准确率: {best_acc:.4f}")
    print("=" * 70)


if __name__ == "__main__":
    main()

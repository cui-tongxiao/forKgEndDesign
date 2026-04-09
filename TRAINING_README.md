# 知识图谱模型训练指南

## 概述

基于高质量标注数据（3,679个实体 + 2,923个关系）训练知识图谱模型。

## 数据统计

- **文件数**: 55个
- **成功率**: 98.2%
- **实体总数**: 3,679个
- **关系总数**: 2,923个
- **实体类型**: 多种（概念、方法、工具等）
- **关系类型**: 多种（定义、应用、包含等）

## 快速开始

### 方法1: 一键启动（推荐）

```bash
python quick_train.py
```

这会：
1. 检查数据质量
2. 自动安装依赖
3. 准备训练数据
4. 提供下一步指引

### 方法2: 分步执行

#### 步骤1: 安装依赖

```bash
pip install -r requirements_training.txt
```

#### 步骤2: 准备数据

```bash
python prepare_training_data.py
```

这会创建：
- `training_data/entity_train.json` - 实体识别训练集
- `training_data/entity_val.json` - 实体识别验证集
- `training_data/entity_test.json` - 实体识别测试集
- `training_data/relation_train.json` - 关系抽取训练集
- `training_data/relation_val.json` - 关系抽取验证集
- `training_data/relation_test.json` - 关系抽取测试集
- `training_data/entity_vocab.json` - 实体类型词汇表
- `training_data/relation_vocab.json` - 关系类型词汇表

#### 步骤3: 训练实体识别模型

```bash
python train_ner_model.py
```

#### 步骤4: 训练关系抽取模型

```bash
python train_re_model.py
```

## 训练配置

配置文件: `training_config.py`

主要参数：
- **模型**: bert-base-chinese
- **批次大小**: 16
- **学习率**: 2e-5
- **训练轮数**: 10
- **最大长度**: 512
- **早停耐心**: 3

## 模型架构

### 实体识别模型
- 基础: BERT-base-chinese
- 分类器: 线性层
- 输出: 实体类型概率分布

### 关系抽取模型
- 基础: BERT-base-chinese
- 输入: [CLS] 主体 [SEP] 客体 [SEP]
- 输出: 关系类型概率分布

## 输出文件

训练完成后会生成：
- `models/best_ner_model.pt` - 最佳实体识别模型
- `models/best_re_model.pt` - 最佳关系抽取模型
- `logs/ner_training.log` - 实体识别训练日志
- `logs/re_training.log` - 关系抽取训练日志

## 性能预期

基于数据质量（A级，98.2%成功率）：

**实体识别**:
- 预期准确率: 85-90%
- 训练时间: 1-2小时（CPU）/ 10-20分钟（GPU）

**关系抽取**:
- 预期准确率: 80-85%
- 训练时间: 1-2小时（CPU）/ 10-20分钟（GPU）

## 硬件要求

**最低配置**:
- CPU: 4核
- 内存: 8GB
- 存储: 5GB

**推荐配置**:
- GPU: NVIDIA GPU (4GB+ VRAM)
- 内存: 16GB
- 存储: 10GB

## 故障排除

### 内存不足
- 减小 `BATCH_SIZE` (16 → 8 → 4)
- 减小 `MAX_LENGTH` (512 → 256)

### CUDA错误
- 设置 `DEVICE = "cpu"` 在 `training_config.py`

### 依赖问题
```bash
pip install --upgrade pip
pip install -r requirements_training.txt --force-reinstall
```

## 下一步

训练完成后：
1. 评估模型性能
2. 部署模型到生产环境
3. 构建知识图谱
4. 开发应用接口

## 文件结构

```
EndDesign/
├── DeepseekLabel/
│   └── annotations.json          # 原始标注数据
├── training_data/                # 训练数据（自动生成）
│   ├── entity_train.json
│   ├── entity_val.json
│   ├── entity_test.json
│   ├── relation_train.json
│   ├── relation_val.json
│   ├── relation_test.json
│   ├── entity_vocab.json
│   └── relation_vocab.json
├── models/                       # 模型文件（自动生成）
│   ├── best_ner_model.pt
│   └── best_re_model.pt
├── logs/                         # 训练日志（自动生成）
│   ├── ner_training.log
│   └── re_training.log
├── training_config.py            # 训练配置
├── prepare_training_data.py      # 数据准备脚本
├── train_ner_model.py           # 实体识别训练
├── train_re_model.py            # 关系抽取训练
├── quick_train.py               # 快速启动脚本
├── start_training.py            # 完整训练流程
└── requirements_training.txt     # 训练依赖
```

## 联系支持

如有问题，请查看日志文件或提交issue。

# 知识图谱模型训练 - 执行总结

## 训练状态

✅ **训练已启动** - 2026-03-10 09:23

## 配置信息

### 数据源
- **标注文件**: `DeepseekLabel/annotations.json`
  - 55个文件
  - 3,679个实体
  - 2,923个关系
  - 14种关系类型
  - 质量评级: A级（98.2%成功率）

- **文本目录**: `pythonProject2/output/txt/`
  - 包含所有原始文本文件
  - 每个文件对应一个标注

### 模型配置
- **基础模型**: chinese-bert-wwm-ext（本地）
- **位置**: `pythonProject2/models/chinese-bert-wwm-ext/`
- **关系类型数**: 14种
- **设备**: CPU

### 训练参数
- **批次大小**: 16
- **训练轮数**: 5 epochs
- **学习率**: 2e-5
- **最大序列长度**: 256
- **优化器**: AdamW
- **学习率调度**: Linear warmup

### 数据划分
- **训练集**: 80%
- **验证集**: 20%
- **分层策略**: 根据样本数自动选择

## 关系类型

训练模型识别以下14种关系：

1. analogous-to（类比）
2. based-on（基于）
3. contains（包含）
4. defined-in（定义于）
5. depends-on（依赖）
6. example-of（示例）
7. has-property（具有属性）
8. invented-by（发明者）
9. is-a（属于）
10. not-used-in（不用于）
11. output-of（输出）
12. produces（产生）
13. proposed-by（提出者）
14. used-in（用于）

## 训练流程

### 阶段1: 数据加载 ✅
- 加载本地BERT模型
- 读取标注数据
- 从文本目录加载原始文本
- 构建关系类型映射

### 阶段2: 数据准备 ✅
- 提取实体对和上下文
- 构造训练样本格式: `[主体] [SEP] [客体] [SEP] [上下文]`
- 划分训练集和验证集

### 阶段3: 模型训练 🔄 进行中
- 每个epoch训练所有样本
- 计算训练损失和指标
- 在验证集上评估
- 保存最佳模型（基于F1分数）

### 阶段4: 模型保存 ⏳ 待完成
- 保存到: `models/kg_relation_model/`
- 包含: 模型权重、tokenizer、关系映射

## 预期结果

基于高质量标注数据（A级），预期性能：

| 指标 | 预期值 |
|------|--------|
| Precision | 82-87% |
| Recall | 78-83% |
| F1 Score | 80-85% |

## 训练时间估算

- **CPU训练**: 30-60分钟（5 epochs）
- **当前设备**: CPU
- **预计完成时间**: 约30-60分钟后

## 输出文件

训练完成后将生成：

```
models/kg_relation_model/
├── config.json              # 模型配置
├── model.safetensors        # 模型权重
├── tokenizer.json           # 分词器
├── tokenizer_config.json    # 分词器配置
└── relation_mapping.json    # 关系类型映射

logs/
└── training.log             # 详细训练日志
```

## 监控训练

### 查看日志
```bash
# 实时查看训练日志
Get-Content logs/training.log -Wait -Tail 50

# 或直接打开文件
notepad logs/training.log
```

### 检查进度
训练日志会显示：
- 每个batch的损失值
- 每个epoch的训练指标（Loss, Precision, Recall, F1）
- 验证集性能
- 最佳模型保存信息

## 训练完成后

### 1. 验证模型
```python
from train_with_local_model import KGTrainer

# 加载训练好的模型
trainer = KGTrainer(
    model_path="models/kg_relation_model",
    num_relations=14
)

# 测试预测
# ... 使用模型进行关系抽取
```

### 2. 评估性能
- 在测试集上评估
- 分析混淆矩阵
- 查看错误案例

### 3. 应用部署
- 构建知识图谱
- 创建REST API
- 集成到应用中

## 故障排除

### 如果训练中断
1. 检查日志文件: `logs/training.log`
2. 查看错误信息
3. 重新运行: `python train_with_local_model.py`

### 如果内存不足
编辑 `train_with_local_model.py`:
```python
batch_size=8  # 减小批次大小
max_length=128  # 减小序列长度
```

### 如果训练太慢
- 考虑使用GPU（如果可用）
- 减少训练轮数: `epochs=3`
- 增大批次大小（如果内存允许）

## 项目文件

### 训练脚本
- `train_with_local_model.py` - 主训练脚本
- `training_config.py` - 训练配置
- `prepare_training_data.py` - 数据准备

### 文档
- `START_TRAINING.md` - 训练指南
- `TRAINING_README.md` - 详细说明
- `TRAINING_SUMMARY.md` - 本文档

### 数据
- `DeepseekLabel/annotations.json` - 标注数据
- `pythonProject2/output/txt/` - 原始文本
- `pythonProject2/models/chinese-bert-wwm-ext/` - 本地BERT模型

## 下一步计划

1. ⏳ 等待训练完成（30-60分钟）
2. ✅ 验证模型性能
3. ✅ 使用模型构建知识图谱
4. ✅ 部署到生产环境
5. ✅ 开发应用接口

## 技术栈

- **深度学习框架**: PyTorch 2.10.0
- **预训练模型**: Transformers 5.3.0
- **基础模型**: chinese-bert-wwm-ext (哈工大讯飞)
- **数据处理**: scikit-learn, numpy
- **日志**: loguru

## 成果

通过本次训练，将获得：

1. **高性能关系抽取模型**
   - 基于3,679个实体和2,923个关系训练
   - 支持14种关系类型识别
   - 预期F1分数: 80-85%

2. **完整的训练流程**
   - 数据准备和预处理
   - 模型训练和验证
   - 模型保存和部署

3. **可复用的代码框架**
   - 易于扩展到新的关系类型
   - 支持增量训练
   - 便于集成到应用中

---

**训练启动时间**: 2026-03-10 09:23  
**预计完成时间**: 2026-03-10 10:00-10:30  
**状态**: 🔄 训练进行中...

请耐心等待训练完成，或查看 `logs/training.log` 了解实时进度。

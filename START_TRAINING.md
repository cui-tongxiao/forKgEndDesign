# 开始训练知识图谱模型

## 项目资源概览

### ✓ 已有资源

1. **高质量标注数据**
   - 位置: `DeepseekLabel/annotations.json`
   - 统计: 55个文件，3,679个实体，2,923个关系
   - 质量: A级（98.2%成功率）
   - 实体类型: 10种（核心概念、算法、数据结构等）
   - 关系类型: 14种（is-a, has-property, used-in等）

2. **本地中文BERT模型**
   - 位置: `pythonProject2/models/chinese-bert-wwm-ext/`
   - 模型: hfl/chinese-bert-wwm-ext（哈工大讯飞联合实验室）
   - 文件: config.json, model.safetensors, tokenizer.json
   - 状态: ✓ 已下载，可直接使用

3. **已训练的关系抽取模型**
   - 位置: `pythonProject2/models/entity_markers_bert/`
   - 包含: 模型权重、tokenizer、关系映射
   - 状态: ✓ 可用于迁移学习

4. **完整训练代码**
   - `pythonProject2/entity_markers_bert.py` - Entity Markers BERT实现
   - `pythonProject2/quick_start.py` - 快速启动脚本
   - `pythonProject2/08_advanced_ner_re.py` - 高级NER和RE

### ✓ 新创建的训练脚本

- `train_with_local_model.py` - 整合版训练脚本（推荐使用）
- `training_config.py` - 训练配置
- `prepare_training_data.py` - 数据准备
- `train_ner_model.py` - 实体识别训练

## 快速开始（推荐）

### 方法1: 使用整合脚本（最简单）

```bash
# 直接运行，使用本地模型和高质量标注数据
python train_with_local_model.py
```

这个脚本会：
1. ✓ 使用本地中文BERT模型（无需下载）
2. ✓ 加载高质量标注数据（3,679实体 + 2,923关系）
3. ✓ 自动划分训练集/验证集（80/20）
4. ✓ 训练关系抽取模型
5. ✓ 保存最佳模型到 `models/kg_relation_model/`

**预期时间**: 
- CPU: 30-60分钟
- GPU: 5-10分钟

**预期性能**:
- F1分数: 80-85%（基于高质量标注数据）

### 方法2: 使用现有训练脚本

```bash
cd pythonProject2
python entity_markers_bert.py
```

需要修改脚本中的路径：
- `ANNOTATIONS_PATH` → `../DeepseekLabel/annotations.json`
- `TEXT_DIR` → `../DeepseekLabel/`（如果需要原始文本）

### 方法3: 分步训练

```bash
# 步骤1: 准备数据
python prepare_training_data.py

# 步骤2: 训练模型
python train_with_local_model.py
```

## 训练配置

### 默认参数

```python
BATCH_SIZE = 16          # 批次大小
EPOCHS = 5               # 训练轮数
LEARNING_RATE = 2e-5     # 学习率
MAX_LENGTH = 256         # 最大序列长度
WARMUP_STEPS = 100       # 预热步数
```

### 调整参数（如果内存不足）

编辑 `train_with_local_model.py`:

```python
# 减小批次大小
batch_size=8  # 或 4

# 减小序列长度
max_length=128
```

## 训练数据统计

基于 `DeepseekLabel/annotations.json`:

```
总文件数: 55
成功率: 98.2%

实体统计:
  总数: 3,679
  类型: 10种
  Top 5:
    - 核心概念: 1,443
    - 算法: 881
    - 数据结构: 497
    - 性能指标: 306
    - 操作结构: 186

关系统计:
  总数: 2,923
  类型: 14种
  Top 5:
    - is-a: 905
    - has-property: 579
    - used-in: 555
    - contains: 506
    - example-of: 219
```

## 训练流程

```
[1/5] 加载本地BERT模型
  ✓ 从 pythonProject2/models/chinese-bert-wwm-ext/

[2/5] 加载标注数据
  ✓ 从 DeepseekLabel/annotations.json
  ✓ 解析 3,679 实体 + 2,923 关系

[3/5] 构建关系类型映射
  ✓ 14种关系类型
  ✓ 创建 relation_to_id 映射

[4/5] 准备训练样本
  ✓ 提取实体对上下文
  ✓ 构造输入格式: [主体] [SEP] [客体] [SEP] [上下文]
  ✓ 划分训练集/验证集 (80/20)

[5/5] 训练模型
  ✓ 每个epoch显示进度条
  ✓ 计算 Precision, Recall, F1
  ✓ 保存最佳模型
```

## 输出文件

训练完成后会生成：

```
models/kg_relation_model/
├── config.json              # 模型配置
├── model.safetensors        # 模型权重
├── tokenizer.json           # 分词器
├── tokenizer_config.json    # 分词器配置
└── relation_mapping.json    # 关系类型映射

logs/
└── training.log             # 训练日志
```

## 监控训练

### 查看实时日志

```bash
# PowerShell
Get-Content logs/training.log -Wait -Tail 50

# 或直接查看文件
notepad logs/training.log
```

### 训练指标

每个epoch会显示：
- **训练集**: Loss, Precision, Recall, F1
- **验证集**: Precision, Recall, F1
- **最佳模型**: 自动保存F1最高的模型

## 故障排除

### 问题1: 内存不足

**症状**: `RuntimeError: CUDA out of memory` 或程序崩溃

**解决**:
```python
# 减小批次大小
batch_size=8  # 或 4

# 减小序列长度
max_length=128
```

### 问题2: 模型加载失败

**症状**: `OSError: Can't load tokenizer`

**解决**:
```bash
# 检查模型文件
ls pythonProject2/models/chinese-bert-wwm-ext/

# 应该包含:
# - config.json
# - model.safetensors
# - tokenizer.json
# - tokenizer_config.json
```

### 问题3: 标注数据格式错误

**症状**: `KeyError: 'annotations'`

**解决**:
```bash
# 检查标注文件格式
python -c "import json; print(json.load(open('DeepseekLabel/annotations.json')).keys())"

# 应该输出: dict_keys(['annotations', 'metadata'])
```

### 问题4: 训练速度慢

**优化**:
1. 使用GPU（如果可用）
2. 增大批次大小（如果内存允许）
3. 减少训练轮数（epochs=3）
4. 使用更小的模型

## 验证训练结果

训练完成后，运行验证脚本：

```python
# 创建 test_model.py
from train_with_local_model import KGTrainer

# 加载模型
trainer = KGTrainer(
    model_path="models/kg_relation_model",
    num_relations=14
)

# 测试预测
text = "快速排序是一种高效的排序算法"
# 使用模型进行预测...
```

## 下一步

训练完成后：

1. **评估模型**
   - 在测试集上评估性能
   - 分析混淆矩阵
   - 查看错误案例

2. **构建知识图谱**
   - 使用训练好的模型抽取关系
   - 导入Neo4j数据库
   - 可视化知识图谱

3. **部署应用**
   - 创建REST API
   - 集成到应用中
   - 提供查询接口

## 性能基准

基于高质量标注数据（A级，98.2%成功率）：

| 指标 | 预期值 | 说明 |
|------|--------|------|
| Precision | 82-87% | 精确率 |
| Recall | 78-83% | 召回率 |
| F1 Score | 80-85% | F1分数 |
| 训练时间 (CPU) | 30-60分钟 | 5 epochs |
| 训练时间 (GPU) | 5-10分钟 | 5 epochs |

## 总结

✓ **数据**: 高质量标注（3,679实体 + 2,923关系）  
✓ **模型**: 本地中文BERT（chinese-bert-wwm-ext）  
✓ **代码**: 完整训练脚本（train_with_local_model.py）  
✓ **配置**: 优化的超参数  

**立即开始训练**:
```bash
python train_with_local_model.py
```

预计30-60分钟后获得可用的知识图谱模型！

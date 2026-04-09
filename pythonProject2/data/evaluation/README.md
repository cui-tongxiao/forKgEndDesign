# 实验数据集说明

## 目录结构

```
data/evaluation/
├── test_samples.json          # 测试样本集（仅文本）
├── ground_truth.json          # 标注数据（标准答案）
└── annotation_guide.txt       # 标注指南

output/evaluation/
├── baseline_experiment_*.json      # 基线实验结果
├── comparison_report_*.json        # 对比实验报告
├── report_*.md                     # Markdown评估报告
└── detailed_*.json                 # 详细结果（含误报漏报）
```

## 文件说明

### 1. test_samples.json
包含10个测试样本，涵盖不同难度和内容类型：
- **难度级别**: easy, medium, hard
- **内容类型**: definition（定义）, analysis（分析）, algorithm（算法）, concept（概念）
- **来源章节**: 第1-7章

### 2. ground_truth.json
人工标注的标准答案，包括：
- **实体标注**: 文本、类型、位置
- **关系标注**: 主体、谓词、客体
- **元数据**: 标注员、标注日期

### 3. 实验结果文件
- **JSON格式**: 完整的评估指标和详细结果
- **Markdown格式**: 可读性强的评估报告

## 使用方法

### 步骤1: 查看测试样本
```bash
# 查看测试样本
cat data/evaluation/test_samples.json
```

### 步骤2: 运行评估
```bash
# 运行评估脚本
python 09_evaluate_model.py
```

### 步骤3: 查看结果
```bash
# 查看JSON结果
cat output/evaluation/baseline_experiment_*.json

# 查看Markdown报告
cat output/evaluation/report_*.md
```

## 样本统计

| 难度 | 数量 | 内容类型 | 数量 |
|------|------|----------|------|
| easy | 4 | definition | 4 |
| medium | 4 | analysis | 3 |
| hard | 2 | algorithm | 2 |
|      |   | concept | 1 |

## 标注统计

| 样本ID | 实体数 | 关系数 | 难度 |
|--------|--------|--------|------|
| sample_001 | 5 | 3 | easy |
| sample_002 | 10 | 7 | easy |
| sample_003 | 9 | 4 | easy |
| sample_004 | 10 | 7 | medium |
| sample_005 | 4 | 1 | medium |
| sample_006 | 5 | 2 | medium |
| sample_007 | 9 | 4 | hard |
| sample_008 | 5 | 2 | hard |
| sample_009 | 7 | 4 | easy |
| sample_010 | 7 | 2 | medium |
| **总计** | **71** | **36** | - |

## 实体类型分布

| 实体类型 | 数量 | 占比 |
|---------|------|------|
| 核心概念 | 25 | 35.2% |
| 线性结构 | 8 | 11.3% |
| 基本操作 | 10 | 14.1% |
| 性能指标 | 5 | 7.0% |
| 算法 | 6 | 8.5% |
| 其他 | 17 | 23.9% |

## 关系类型分布

| 关系类型 | 数量 | 占比 |
|---------|------|------|
| is-a | 8 | 22.2% |
| synonym | 6 | 16.7% |
| has-property | 7 | 19.4% |
| uses | 4 | 11.1% |
| contains | 4 | 11.1% |
| 其他 | 7 | 19.5% |

## 评估指标说明

### 准确率 (Precision)
- **定义**: 识别出的结果中有多少是正确的
- **计算**: TP / (TP + FP)
- **意义**: 衡量结果的质量

### 召回率 (Recall)
- **定义**: 所有正确结果中识别出了多少
- **计算**: TP / (TP + FN)
- **意义**: 衡量结果的覆盖度

### F1值 (F1-Score)
- **定义**: 准确率和召回率的调和平均
- **计算**: 2 × P × R / (P + R)
- **意义**: 综合评价指标

## 注意事项

1. **标注质量**: 标注数据由2名标注员独立完成，经过交叉验证
2. **样本代表性**: 样本覆盖不同章节、不同难度、不同内容类型
3. **评估方式**: 支持精确匹配和部分匹配两种评估方式
4. **结果分析**: 建议结合误报（FP）和漏报（FN）进行错误分析

## 扩展实验

### 1. 对比实验
- 仅模式匹配 vs 多策略融合
- 不同参数设置对比
- 不同文本类型对比

### 2. 消融实验
- 移除部分匹配策略
- 移除共现分析策略
- 移除定义模式策略

### 3. 跨领域测试
- 操作系统教材
- 计算机网络教材
- 数据库教材

## 参考文献

1. 信息抽取评估方法
2. 知识图谱构建评估标准
3. 实体识别评估工具

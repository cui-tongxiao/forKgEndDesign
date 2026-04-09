# 自定义实验系统使用指南

## 系统概述

这是一个灵活的实验评估系统，允许你：
1. 在 `experimentData/` 文件夹中放置任意数量的文本文件（text1.txt, text2.txt, ...）
2. 在 `annotations.json` 中标注这些文件的实体和关系
3. 运行程序自动提取实体和关系
4. 对比标注数据和提取结果，计算准确率、召回率、F1值

---

## 快速开始

### 1. 准备实验数据

#### 步骤1：创建文本文件
在 `experimentData/` 目录下创建文本文件：

```
experimentData/
├── text1.txt
├── text2.txt
├── text3.txt
└── ...
```

**示例文件内容**：
```
# text1.txt
栈是一种后进先出的数据结构。栈的基本操作包括入栈和出栈。

# text2.txt
队列是一种先进先出的线性结构。队列的操作在队头和队尾进行。

# text3.txt
二叉搜索树是一种特殊的二叉树，支持高效的查找、插入和删除操作。
```

#### 步骤2：标注数据
编辑 `experimentData/annotations.json`：

```json
{
  "metadata": {
    "dataset_name": "我的实验数据集",
    "description": "数据结构知识图谱评估",
    "created_date": "2024-03-09",
    "annotator": "张三"
  },
  "annotations": {
    "text1.txt": {
      "entities": [
        {"text": "栈", "type": "线性结构", "start": 0, "end": 1},
        {"text": "后进先出", "type": "核心概念", "start": 6, "end": 10},
        {"text": "入栈", "type": "基本操作", "start": 24, "end": 26},
        {"text": "出栈", "type": "基本操作", "start": 27, "end": 29}
      ],
      "relations": [
        {"subject": "栈", "predicate": "follows", "object": "后进先出"}
      ]
    },
    "text2.txt": {
      "entities": [
        {"text": "队列", "type": "线性结构", "start": 0, "end": 2},
        {"text": "先进先出", "type": "核心概念", "start": 6, "end": 10},
        {"text": "队头", "type": "核心概念", "start": 24, "end": 26},
        {"text": "队尾", "type": "核心概念", "start": 27, "end": 29}
      ],
      "relations": [
        {"subject": "队列", "predicate": "follows", "object": "先进先出"}
      ]
    }
  }
}
```

### 2. 运行实验

```bash
# 运行实验（自动命名）
python run_custom_experiment.py

# 运行命名实验
python run_custom_experiment.py my_experiment_name
```

### 3. 查看结果

实验结果保存在 `output/experiments/` 目录：

```
output/experiments/
├── {实验名}_summary_{时间戳}.json      # 总结结果
├── {实验名}_predicted_{时间戳}.json    # 模型预测结果
├── {实验名}_comparison_{时间戳}.json   # 详细对比（含误报漏报）
└── {实验名}_report_{时间戳}.md         # Markdown报告
```

---

## 输出文件说明

### 1. summary.json - 总结结果
包含整体评估指标：
```json
{
  "experiment_name": "my_experiment",
  "timestamp": "2024-03-09 15:30:00",
  "file_count": 3,
  "average_entity_exact_match": {
    "precision": 0.85,
    "recall": 0.78,
    "f1": 0.81,
    "tp": 34,
    "fp": 6,
    "fn": 9
  },
  "average_relation": {
    "precision": 0.72,
    "recall": 0.65,
    "f1": 0.68,
    "tp": 13,
    "fp": 5,
    "fn": 7
  }
}
```

### 2. predicted.json - 预测结果
模型提取的实体和关系：
```json
{
  "text1.txt": {
    "filename": "text1.txt",
    "entities": [
      {"text": "栈", "entity_type": "线性结构", ...},
      {"text": "后进先出", "entity_type": "核心概念", ...}
    ],
    "relations": [
      {"subject": "栈", "predicate": "follows", "object": "后进先出"}
    ]
  }
}
```

### 3. comparison.json - 详细对比
包含误报（FP）和漏报（FN）：
```json
{
  "text1.txt": {
    "predicted_entities": [...],
    "ground_truth_entities": [...],
    "entity_fp": [("误报实体", "类型")],
    "entity_fn": [("漏报实体", "类型")],
    "relation_fp": [("主体", "谓词", "客体")],
    "relation_fn": [("主体", "谓词", "客体")]
  }
}
```

### 4. report.md - Markdown报告
可读性强的评估报告，包含：
- 总体结果表格
- 各文件详细结果
- 评估指标说明

---

## 标注格式说明

### 实体标注
```json
{
  "text": "实体文本",
  "type": "实体类型",
  "start": 起始位置,
  "end": 结束位置
}
```

**实体类型**：
- 核心概念、数据结构、算法、基本操作
- 线性结构、树形结构、图结构
- 性能指标、存储结构、应用场景等

### 关系标注
```json
{
  "subject": "主体实体",
  "predicate": "关系类型",
  "object": "客体实体"
}
```

**关系类型**：
- is-a（属于）、contains（包含）、uses（使用）
- implemented-by（实现）、follows（遵循）
- prerequisite-for（前置）、optimizes（优化）等

---

## 使用示例

### 示例1：基础实验

```bash
# 1. 准备3个文本文件
echo "栈是后进先出的结构" > experimentData/text1.txt
echo "队列是先进先出的结构" > experimentData/text2.txt
echo "树是层次结构" > experimentData/text3.txt

# 2. 标注数据（编辑 annotations.json）

# 3. 运行实验
python run_custom_experiment.py basic_test

# 4. 查看结果
cat output/experiments/basic_test_report_*.md
```

### 示例2：批量实验

```python
# batch_experiment.py
from run_custom_experiment import CustomExperimentEvaluator

evaluator = CustomExperimentEvaluator()

# 运行多个实验
experiments = ['exp1', 'exp2', 'exp3']
results = []

for exp_name in experiments:
    result = evaluator.run_experiment(exp_name)
    results.append(result)

# 对比结果
for result in results:
    print(f"{result['experiment_name']}: F1={result['average_entity_exact_match']['f1']:.2%}")
```

### 示例3：错误分析

```python
import json

# 读取对比结果
with open('output/experiments/my_experiment_comparison_*.json', 'r', encoding='utf-8') as f:
    comparison = json.load(f)

# 分析误报
for filename, data in comparison.items():
    print(f"\n文件: {filename}")
    print(f"误报实体: {data['entity_fp']}")
    print(f"漏报实体: {data['entity_fn']}")
    print(f"误报关系: {data['relation_fp']}")
    print(f"漏报关系: {data['relation_fn']}")
```

---

## 实验流程

```
1. 准备数据
   ├─ 创建文本文件 (text1.txt, text2.txt, ...)
   └─ 标注实体和关系 (annotations.json)

2. 运行实验
   └─ python run_custom_experiment.py [实验名]

3. 查看结果
   ├─ 总结结果 (summary.json)
   ├─ 预测结果 (predicted.json)
   ├─ 详细对比 (comparison.json)
   └─ Markdown报告 (report.md)

4. 分析错误
   ├─ 查看误报和漏报
   ├─ 分析错误原因
   └─ 优化系统

5. 迭代改进
   ├─ 调整词典和规则
   ├─ 重新运行实验
   └─ 对比改进效果
```

---

## 常见问题

### Q1: 如何添加更多文本文件？
直接在 `experimentData/` 目录下创建 `textN.txt` 文件，并在 `annotations.json` 中添加对应的标注。

### Q2: 标注数据中的 start 和 end 如何确定？
- start: 实体在文本中的起始字符位置（从0开始）
- end: 实体在文本中的结束字符位置（不包含）
- 例如："栈是一种结构" 中 "栈" 的位置是 start=0, end=1

### Q3: 如何处理没有标注的文件？
系统会自动跳过没有标注的文件，并显示警告信息。

### Q4: 如何对比多个实验？
```python
import json
import pandas as pd

experiments = ['exp1', 'exp2', 'exp3']
data = []

for exp in experiments:
    with open(f'output/experiments/{exp}_summary_*.json', 'r') as f:
        result = json.load(f)
        data.append({
            'experiment': exp,
            'entity_f1': result['average_entity_exact_match']['f1'],
            'relation_f1': result['average_relation']['f1']
        })

df = pd.DataFrame(data)
print(df)
```

### Q5: 如何导出Excel格式的结果？
```python
import pandas as pd
import json

with open('output/experiments/my_experiment_summary_*.json', 'r') as f:
    data = json.load(f)

# 转换为DataFrame
results = []
for detail in data['detailed_results']:
    results.append({
        'filename': detail['filename'],
        'entity_precision': detail['entity_exact_match']['precision'],
        'entity_recall': detail['entity_exact_match']['recall'],
        'entity_f1': detail['entity_exact_match']['f1'],
        'relation_precision': detail['relation']['precision'],
        'relation_recall': detail['relation']['recall'],
        'relation_f1': detail['relation']['f1']
    })

df = pd.DataFrame(results)
df.to_excel('experiment_results.xlsx', index=False)
```

---

## 目录结构

```
pythonProject2/
├── experimentData/              # 实验数据目录
│   ├── text1.txt               # 文本文件1
│   ├── text2.txt               # 文本文件2
│   ├── text3.txt               # 文本文件3
│   └── annotations.json        # 标注数据
│
├── output/
│   └── experiments/            # 实验结果目录
│       ├── {实验名}_summary_{时间}.json
│       ├── {实验名}_predicted_{时间}.json
│       ├── {实验名}_comparison_{时间}.json
│       └── {实验名}_report_{时间}.md
│
└── run_custom_experiment.py    # 实验运行脚本
```

---

## 下一步

1. **准备你的数据**：在 `experimentData/` 中创建文本文件
2. **标注数据**：编辑 `annotations.json`
3. **运行实验**：`python run_custom_experiment.py`
4. **分析结果**：查看生成的报告和对比文件
5. **优化改进**：根据误报漏报调整系统

祝实验顺利！🎉

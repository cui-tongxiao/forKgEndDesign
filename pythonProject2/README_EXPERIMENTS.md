# 实验评估系统文档索引

本项目提供两套实验评估系统，根据需求选择使用：

---

## 📚 文档导航

### 核心文档
1. **CUSTOM_EXPERIMENT_GUIDE.md** ⭐ 推荐
   - 自定义实验系统使用指南
   - 适合快速实验和迭代测试
   - 灵活的数据格式

2. **EVALUATION_GUIDE.md**
   - 标准评估系统详细指南
   - 包含评估方法论和标注规范
   - 适合正式评估和论文实验

3. **PROJECT_SUMMARY.md**
   - 项目总结报告
   - 系统特点与价值分析
   - 改进建议

---

## 🚀 快速开始

### 方案A：自定义实验（推荐用于日常测试）

```bash
# 1. 准备数据
# 在 experimentData/ 目录下创建 text1.txt, text2.txt 等文件
# 编辑 experimentData/annotations.json 标注数据

# 2. 运行实验
python run_custom_experiment.py my_experiment

# 3. 查看结果
cat output/experiments/my_experiment_report_*.md
```

**优点**：
- ✅ 灵活的文件格式
- ✅ 快速迭代测试
- ✅ 简单易用

**适用场景**：
- 日常开发测试
- 快速验证想法
- 小规模实验

---

### 方案B：标准评估（用于正式评估）

```bash
# 1. 使用标准数据集
# data/evaluation/ground_truth.json (已包含10个标注样本)

# 2. 运行评估
python 09_evaluate_model.py baseline_experiment

# 3. 查看结果
cat output/evaluation/report_*.md
```

**优点**：
- ✅ 标准化评估流程
- ✅ 详细的错误分析
- ✅ 适合论文实验

**适用场景**：
- 正式性能评估
- 论文实验数据
- 系统对比测试

---

## 📁 目录结构

```
pythonProject2/
│
├── 实验系统
│   ├── run_custom_experiment.py          # 自定义实验脚本 ⭐
│   ├── 09_evaluate_model.py              # 标准评估脚本
│   └── experiment_manager.py             # 结果管理器
│
├── 实验数据
│   ├── experimentData/                   # 自定义实验数据 ⭐
│   │   ├── text1.txt, text2.txt, ...
│   │   └── annotations.json
│   │
│   └── data/evaluation/                  # 标准评估数据
│       ├── ground_truth.json             # 标注数据（10个样本）
│       └── test_samples.json             # 测试样本
│
├── 文档
│   ├── CUSTOM_EXPERIMENT_GUIDE.md        # 自定义实验指南 ⭐
│   ├── EVALUATION_GUIDE.md               # 标准评估指南
│   ├── PROJECT_SUMMARY.md                # 项目总结
│   └── README_EXPERIMENTS.md             # 本文件
│
└── 输出结果
    ├── output/experiments/               # 自定义实验结果
    └── output/evaluation/                # 标准评估结果
```

---

## 🎯 选择指南

### 什么时候用自定义实验？
- ✅ 需要快速测试几个文本
- ✅ 数据格式灵活多变
- ✅ 迭代开发阶段
- ✅ 探索性实验

### 什么时候用标准评估？
- ✅ 需要正式的性能报告
- ✅ 论文实验数据
- ✅ 系统对比测试
- ✅ 标准化评估流程

---

## 📊 评估指标说明

两套系统都提供以下指标：

- **准确率 (Precision)**: 识别出的结果中有多少是正确的
- **召回率 (Recall)**: 所有正确结果中识别出了多少
- **F1值 (F1-Score)**: 准确率和召回率的调和平均
- **TP/FP/FN**: 真阳性/假阳性/假阴性统计

---

## 🔧 常用命令

### 自定义实验
```bash
# 运行实验
python run_custom_experiment.py [实验名]

# 查看结果
ls output/experiments/
cat output/experiments/*_report_*.md
```

### 标准评估
```bash
# 运行评估
python 09_evaluate_model.py [实验名]

# 查看结果
ls output/evaluation/
cat output/evaluation/report_*.md
```

---

## 📖 详细文档

- **自定义实验详细说明**: 查看 `CUSTOM_EXPERIMENT_GUIDE.md`
- **标准评估详细说明**: 查看 `EVALUATION_GUIDE.md`
- **项目总体介绍**: 查看 `PROJECT_SUMMARY.md`

---

## 💡 建议

1. **日常开发**: 使用自定义实验系统（更灵活）
2. **正式评估**: 使用标准评估系统（更规范）
3. **两者结合**: 先用自定义系统快速迭代，再用标准系统正式评估

---

## 🆘 需要帮助？

- 自定义实验问题: 查看 `CUSTOM_EXPERIMENT_GUIDE.md`
- 标准评估问题: 查看 `EVALUATION_GUIDE.md`
- 系统整体问题: 查看 `PROJECT_SUMMARY.md`

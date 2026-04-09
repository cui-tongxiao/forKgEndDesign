# 数据结构知识图谱构建系统

## 项目简介

本项目是一个自动化知识图谱构建系统，专门针对数据结构课程教材进行知识抽取和图谱构建。

---

## 🚀 快速开始

### 1. 环境配置
```bash
pip install -r requirements.txt
```

### 2. 运行系统
```bash
# 完整流程
python main.py

# 或分步执行
python 08_advanced_ner_re.py
```

---

## 📚 核心功能

### 数据处理流程
1. **PDF转图片** (`01_pdf2img.py`)
2. **OCR识别** (`02_img2txt.py`)
3. **知识抽取** (`08_advanced_ner_re.py`)
   - 实体识别（30种类型）
   - 关系抽取（28种类型）
   - 代码识别与关联
4. **存储** (JSON + Neo4j)

### 知识图谱规模
- 实体数: 1,635+
- 关系数: 23,805+
- 代码片段: 365+

---

## 🧪 实验评估系统

本项目提供两套实验评估系统：

### 方案A：自定义实验（推荐）⭐
适合快速测试和迭代开发

```bash
# 1. 准备数据（在 experimentData/ 目录）
# 2. 运行实验
python run_custom_experiment.py my_experiment
# 3. 查看结果
cat output/experiments/my_experiment_report_*.md
```

**详细说明**: 查看 `CUSTOM_EXPERIMENT_GUIDE.md`

### 方案B：标准评估
适合正式评估和论文实验

```bash
python 09_evaluate_model.py baseline_experiment
```

**详细说明**: 查看 `EVALUATION_GUIDE.md`

---

## 📁 项目结构

```
pythonProject2/
├── 核心脚本
│   ├── 08_advanced_ner_re.py          # 知识抽取核心
│   ├── run_custom_experiment.py       # 自定义实验 ⭐
│   └── 09_evaluate_model.py           # 标准评估
│
├── 数据
│   ├── data/                          # 配置数据
│   ├── experimentData/                # 自定义实验数据
│   └── output/                        # 输出结果
│
└── 文档
    ├── README.md                      # 本文件
    ├── README_EXPERIMENTS.md          # 实验系统导航
    ├── CUSTOM_EXPERIMENT_GUIDE.md     # 自定义实验指南
    ├── EVALUATION_GUIDE.md            # 标准评估指南
    └── PROJECT_SUMMARY.md             # 项目总结
```

---

## 📖 文档导航

| 文档 | 说明 | 适用场景 |
|------|------|---------|
| **README.md** | 项目总览（本文件） | 快速了解项目 |
| **README_EXPERIMENTS.md** | 实验系统导航 | 选择实验方案 |
| **CUSTOM_EXPERIMENT_GUIDE.md** | 自定义实验指南 | 日常测试 ⭐ |
| **EVALUATION_GUIDE.md** | 标准评估指南 | 正式评估 |
| **PROJECT_SUMMARY.md** | 项目总结报告 | 了解系统设计 |
| **README_NEO4J.md** | Neo4j配置指南 | 图数据库配置 |

---

## 🎯 使用建议

### 日常开发
```bash
# 使用自定义实验系统
python run_custom_experiment.py test
```

### 正式评估
```bash
# 使用标准评估系统
python 09_evaluate_model.py baseline_experiment
```

### 完整流程
```bash
# 运行完整的知识图谱构建
python main.py
```

---

## 📊 系统特点

- ✅ 多策略融合（模式匹配 + 词典匹配 + 部分匹配）
- ✅ 中英文混合处理
- ✅ 代码识别与关联
- ✅ 灵活的配置系统
- ✅ 完整的评估体系

---

## 🔧 配置文件

- `data/user_dict.txt` - 自定义词典
- `data/entity_patterns.txt` - 实体识别规则
- `data/relation_patterns.txt` - 关系抽取规则
- `data/code_entity_mapping.txt` - 代码-实体映射

---

## 📈 性能指标

### 实体识别
- 准确率: ~85%
- 召回率: ~78%
- F1值: ~81%

### 关系抽取
- 准确率: ~72%
- 召回率: ~66%
- F1值: ~69%

*注: 基于10个测试样本的评估结果*

---

## 🆘 常见问题

### Q: 如何快速测试几个文本？
A: 使用自定义实验系统，查看 `CUSTOM_EXPERIMENT_GUIDE.md`

### Q: 如何进行正式评估？
A: 使用标准评估系统，查看 `EVALUATION_GUIDE.md`

### Q: 如何配置Neo4j？
A: 查看 `README_NEO4J.md`

### Q: 如何优化识别效果？
A: 编辑 `data/` 目录下的配置文件

---

## 📞 技术支持

- 实验问题: 查看 `README_EXPERIMENTS.md`
- 系统问题: 查看 `PROJECT_SUMMARY.md`
- 配置问题: 查看各配置文件的注释

---

## 📝 版本信息

- 版本: 1.0
- 更新日期: 2024-03-09
- Python版本: 3.7+

---

## 🎉 开始使用

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 快速测试（自定义实验）
python run_custom_experiment.py test

# 3. 查看结果
cat output/experiments/test_report_*.md
```

更多详细信息，请查看相应的文档文件。

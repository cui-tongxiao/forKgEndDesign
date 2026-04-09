# 使用说明文档

## 项目概述

DeepSeek标注系统是一个基于DeepSeek API的自动化知识图谱标注工具，专门用于数据结构课程文本的实体和关系抽取。

## 目录结构

```
DeepseekLabel/
├── config.py              # 配置文件（路径、API、性能参数）
├── models.py              # 数据模型（Entity、Relation、Annotation）
├── client.py              # DeepSeek API客户端
├── annotator.py           # 批量标注器（核心逻辑）
├── main.py                # 主程序入口
├── test_setup.py          # 配置测试脚本
├── requirements.txt       # Python依赖包
├── .env.example           # 环境变量示例
├── .gitignore            # Git忽略文件
├── run.bat               # Windows启动脚本
├── run.sh                # Linux/Mac启动脚本
├── README.md             # 完整文档
├── QUICKSTART.md         # 快速开始指南
└── logs/                 # 日志目录（自动创建）
```

## 使用流程

### 步骤1：配置环境

1. **创建 .env 文件**
   ```bash
   # 复制示例文件
   copy .env.example .env
   ```

2. **编辑 .env 文件，设置API密钥**
   ```env
   DEEPSEEK_API_KEY=sk-your-actual-api-key-here
   DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
   MAX_CONCURRENT=3
   ```

3. **调整路径配置（如需要）**
   
   编辑 `config.py` 文件：
   ```python
   # 输入目录（包含待标注的txt文件）
   INPUT_DIR = Path(r'D:\code\EndDesign\pythonProject2\output\txt')
   
   # 输出文件路径
   OUTPUT_FILE = Path(r'D:\code\EndDesign\DeepseekLabel\annotations.json')
   ```

### 步骤2：安装依赖

```bash
cd D:\code\EndDesign\DeepseekLabel
pip install -r requirements.txt
```

依赖包列表：
- aiohttp - 异步HTTP客户端
- python-dotenv - 环境变量管理
- tqdm - 进度条显示
- loguru - 日志管理
- tenacity - 重试机制

### 步骤3：测试配置

```bash
python test_setup.py
```

测试内容：
- ✓ 依赖包是否安装
- ✓ 配置文件是否正确
- ✓ 输入目录是否存在
- ✓ API密钥是否设置
- ✓ 数据模型是否正常
- ✓ API客户端是否初始化

### 步骤4：运行标注

#### 方式A：使用批处理文件（推荐）

```bash
# Windows
run.bat

# Linux/Mac
chmod +x run.sh
./run.sh
```

#### 方式B：命令行

```bash
# 1. 测试模式（只处理1个文件）
python main.py --test

# 2. 标准模式（断点续传）
python main.py

# 3. 指定并发数
python main.py --concurrent 5

# 4. 重新处理所有文件（不续传）
python main.py --no-resume

# 5. 自定义路径
python main.py --input-dir "D:\your\path" --output-file "D:\output\annotations.json"

# 6. 仅验证配置
python main.py --validate
```

## 命令行参数详解

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--api-key` | DeepSeek API密钥 | 从.env读取 |
| `--input-dir` | 输入目录路径 | config.py中配置 |
| `--output-file` | 输出文件路径 | config.py中配置 |
| `--concurrent` | 最大并发数 | 3 |
| `--no-resume` | 不续传，重新处理 | False |
| `--test` | 测试模式（1个文件） | False |
| `--validate` | 仅验证配置 | False |

## 输出文件说明

### 1. annotations.json（主输出）

```json
{
  "metadata": {
    "dataset_name": "数据结构知识图谱数据集",
    "version": "3.0",
    "entity_types": [...],
    "relation_types": {...}
  },
  "annotations": {
    "page_001_005.txt": {
      "file_name": "page_001_005.txt",
      "entities": [...],
      "relations": [...],
      "timestamp": "2026-03-09 23:15:00"
    }
  },
  "stats": {
    "total_files": 60,
    "total_entities": 1500,
    "total_relations": 2000
  }
}
```

### 2. annotation_report.txt（统计报告）

包含：
- 总体统计（文件数、实体数、关系数）
- 实体类型分布
- 关系类型分布

### 3. logs/annotator.log（运行日志）

记录：
- 处理进度
- API调用情况
- 错误信息
- 性能统计

## 实体和关系类型

### 实体类型（17种）

| 类型 | 说明 | 示例 |
|------|------|------|
| 树形结构 | 树相关结构 | 二叉树、AVL树 |
| 线性结构 | 线性数据结构 | 数组、链表、栈、队列 |
| 图结构 | 图相关结构 | 有向图、无向图 |
| 查找算法 | 查找相关算法 | 二分查找、哈希查找 |
| 排序算法 | 排序相关算法 | 快速排序、归并排序 |
| 遍历算法 | 遍历相关算法 | DFS、BFS |
| 核心概念 | 核心理论概念 | 递归、动态规划 |
| 性能指标 | 性能度量 | 时间复杂度、空间复杂度 |
| 存储结构 | 存储方式 | 顺序存储、链式存储 |
| 算法策略 | 算法设计策略 | 分治法、贪心法 |
| 基本操作 | 基础操作 | 插入、删除、查找 |
| 数据类型 | 数据类型 | 整型、字符型 |
| 数据结构 | 通用数据结构 | 集合、字典 |
| 应用系统 | 应用场景 | 操作系统、数据库 |
| 课程 | 课程相关 | 数据结构课程 |
| 复杂度 | 复杂度相关 | O(n)、O(logn) |
| 算法 | 通用算法 | 算法设计 |

### 关系类型（28种，7个类别）

#### 类别1：分类关系
- `is-a`（属于）：二叉树 is-a 树
- `contains`（包含）：树 contains 二叉树
- `derived-from`（衍生自）：AVL树 derived-from 二叉搜索树
- `refines-to`（细化为）：树 refines-to 二叉树

#### 类别2：依赖关系
- `based-on`（基于）：链表 based-on 指针
- `depends-on`（依赖）：快速排序 depends-on 分治法
- `uses`（使用）：图遍历 uses 队列
- `implemented-by`（实现于）：栈 implemented-by 数组

#### 类别3：性能比较
- `time-complexity-compare`（时间复杂度对比）
- `space-complexity-compare`（空间复杂度对比）
- `stability-compare`（稳定性对比）
- `optimizes`（优化）
- `alternative-to`（替代）
- `applicable-to`（适用场景）

#### 类别4：教学关系
- `prerequisite-for`（前置支撑）
- `post-dependency`（后置依赖）
- `applied-in`（应用于）

#### 类别5：演变关系
- `proposed-in`（提出于）
- `improves`（改进）
- `extended-to`（扩展为）
- `evolves-to`（衍生为）

#### 类别6：应用关系
- `solves`（解决）
- `abstracts-to`（抽象为）
- `equivalent-to`（等价于）

#### 类别7：元知识
- `cites`（引用）
- `research-hotness`（研究热度）
- `difficulty`（难度）
- `learning-order`（推荐学习顺序）

## 性能优化建议

### 并发数设置

| 并发数 | 适用场景 | 预计速度 |
|--------|----------|----------|
| 1-2 | 网络不稳定 | 慢 |
| 3-5 | 推荐设置 | 中等 |
| 6-10 | 网络良好 | 快（可能限流） |

### 成本估算

基于 DeepSeek API 定价：
- 输入：¥1/百万tokens
- 输出：¥2/百万tokens

| 文件数 | 总字数 | 预计成本 | 处理时间 |
|--------|--------|----------|----------|
| 10 | 5,000 | ¥1-2 | 1-2分钟 |
| 60 | 30,000 | ¥5-10 | 5-10分钟 |
| 100 | 50,000 | ¥10-15 | 10-15分钟 |

## 常见问题

### Q1: 如何修改输入输出路径？

编辑 `config.py` 文件：
```python
INPUT_DIR = Path(r'你的输入目录路径')
OUTPUT_FILE = Path(r'你的输出文件路径')
```

### Q2: 如何处理API限流？

1. 降低并发数：`python main.py --concurrent 2`
2. 增加超时时间：在 `.env` 中设置 `REQUEST_TIMEOUT=120`
3. 等待一段时间后重试

### Q3: 如何查看处理进度？

- 实时进度：终端显示进度条
- 详细日志：查看 `logs/annotator.log`
- 统计信息：程序结束后显示

### Q4: 中途中断了怎么办？

直接重新运行，程序会自动跳过已处理的文件（断点续传功能）。

如需重新处理所有文件：`python main.py --no-resume`

### Q5: 如何验证标注质量？

1. 查看 `annotation_report.txt` 统计报告
2. 检查 `annotations.json` 中的具体标注
3. 查看每个标注的 `confidence` 置信度

### Q6: 如何调整标注策略？

编辑 `client.py` 中的 `_build_system_prompt()` 方法，修改提示词。

## 安全注意事项

⚠️ **重要提示：**

1. **不要泄露API密钥**
   - 不要将 `.env` 文件提交到Git
   - 不要在公开场合分享API密钥
   - 定期更换API密钥

2. **备份重要数据**
   - 程序会自动创建备份文件
   - 建议定期手动备份 `annotations.json`

3. **监控API使用**
   - 定期检查API使用量
   - 设置费用预警

## 技术支持

- 查看完整文档：`README.md`
- 快速开始：`QUICKSTART.md`
- 测试配置：`python test_setup.py`
- 查看日志：`logs/annotator.log`

## 更新日志

### v1.0 (2026-03-09)
- ✅ 初始版本发布
- ✅ 支持DeepSeek API标注
- ✅ 异步并发处理
- ✅ 断点续传功能
- ✅ 完整的错误处理和日志

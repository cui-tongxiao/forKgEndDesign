# 数据结构知识图谱标注工具

基于 DeepSeek API 的自动化知识图谱标注系统

## 项目结构

```
DeepseekLabel/
├── .env                # 环境变量配置（包含API密钥）
├── config.py           # 配置文件
├── models.py           # 数据模型
├── client.py          # DeepSeek API客户端
├── annotator.py       # 批量标注器
├── main.py            # 主程序入口
├── requirements.txt   # Python依赖包
├── README.md          # 本文件
├── logs/              # 日志目录（自动创建）
└── annotations.json   # 标注结果（自动生成）
```

## 快速开始

### 1. 安装依赖

```bash
cd D:\code\EndDesign\DeepseekLabel
pip install -r requirements.txt
```

### 2. 配置API密钥

编辑 `.env` 文件，设置你的 DeepSeek API 密钥：

```env
DEEPSEEK_API_KEY=sk-your-actual-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

**⚠️ 安全提示：**
- 不要将 API 密钥提交到 Git 仓库
- 不要在公开场合分享 API 密钥
- 定期更换 API 密钥

### 3. 验证配置

```bash
python main.py --validate
```

### 4. 运行标注

```bash
# 标准模式（断点续传）
python main.py

# 测试模式（只处理1个文件）
python main.py --test

# 指定并发数
python main.py --concurrent 3

# 重新处理所有文件
python main.py --no-resume
```

## 配置说明

### 路径配置

在 `config.py` 中修改：

```python
# 输入目录（包含待标注的txt文件）
INPUT_DIR = Path(r'D:\code\EndDesign\pythonProject2\output\txt')

# 输出文件路径
OUTPUT_FILE = Path(r'D:\code\EndDesign\DeepseekLabel\annotations.json')
```

### 性能配置

在 `.env` 中调整：

```env
MAX_CONCURRENT=3        # 最大并发数（建议2-5）
REQUEST_TIMEOUT=60      # 请求超时时间（秒）
MAX_RETRIES=3          # 最大重试次数
CACHE_SIZE=100         # 缓存大小
LOG_LEVEL=INFO         # 日志级别
```

## 实体和关系类型

### 实体类型（17种）

- 树形结构、线性结构、图结构
- 查找算法、排序算法、遍历算法
- 核心概念、性能指标、存储结构
- 算法策略、基本操作、数据类型
- 数据结构、应用系统、课程
- 复杂度、算法

### 关系类型（28种，7个类别）

**类别1 - 分类关系：**
- is-a（属于）
- contains（包含）
- derived-from（衍生自）
- refines-to（细化为）

**类别2 - 依赖关系：**
- based-on（基于）
- depends-on（依赖）
- uses（使用）
- implemented-by（实现于）

**类别3 - 性能比较：**
- time-complexity-compare（时间复杂度对比）
- space-complexity-compare（空间复杂度对比）
- stability-compare（稳定性对比）
- optimizes（优化）
- alternative-to（替代）
- applicable-to（适用场景）

**类别4 - 教学关系：**
- prerequisite-for（前置支撑）
- post-dependency（后置依赖）
- applied-in（应用于）

**类别5 - 演变关系：**
- proposed-in（提出于）
- improves（改进）
- extended-to（扩展为）
- evolves-to（衍生为）

**类别6 - 应用关系：**
- solves（解决）
- abstracts-to（抽象为）
- equivalent-to（等价于）

**类别7 - 元知识：**
- cites（引用）
- research-hotness（研究热度）
- difficulty（难度）
- learning-order（推荐学习顺序）

## 输出格式

标注结果保存为 JSON 格式：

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
      "entities": [
        {
          "text": "二叉树",
          "type": "树形结构",
          "start": 0,
          "end": 3,
          "confidence": 0.95
        }
      ],
      "relations": [
        {
          "subject": "二叉树",
          "predicate": "is-a",
          "object": "树",
          "confidence": 0.9,
          "category": 1
        }
      ]
    }
  },
  "stats": {
    "total_files": 60,
    "total_entities": 1500,
    "total_relations": 2000
  }
}
```

## 命令行参数

```bash
python main.py [选项]

选项：
  --api-key KEY          指定DeepSeek API密钥
  --input-dir DIR        指定输入目录
  --output-file FILE     指定输出文件路径
  --concurrent N         设置最大并发数（默认3）
  --no-resume           重新处理所有文件（不续传）
  --test                测试模式（只处理1个文件）
  --validate            验证API密钥和配置
  -h, --help            显示帮助信息
```

## 功能特性

✅ **异步并发处理** - 支持多文件并发标注，提高效率  
✅ **断点续传** - 自动跳过已处理文件，支持中断恢复  
✅ **智能重试** - 网络错误自动重试，指数退避策略  
✅ **结果缓存** - 相同文本使用缓存，减少API调用  
✅ **进度显示** - 实时显示处理进度和统计信息  
✅ **错误处理** - 完善的异常处理和日志记录  
✅ **统计报告** - 自动生成标注统计报告  

## 日志和报告

- **运行日志**：`logs/annotator.log`
- **标注结果**：`annotations.json`
- **统计报告**：`annotation_report.txt`

## 成本估算

基于 DeepSeek API 定价：
- 输入：¥1/百万tokens
- 输出：¥2/百万tokens

处理 60 个文件（约 30,000 字）：
- 预计成本：¥5-10
- 处理时间：5-10 分钟（并发3）

## 故障排除

### API密钥错误
```
错误: 请在.env文件中设置DEEPSEEK_API_KEY
解决: 编辑.env文件，设置正确的API密钥
```

### 网络超时
```
错误: API请求超时
解决: 增加 REQUEST_TIMEOUT 值或降低 MAX_CONCURRENT
```

### 限流错误
```
错误: API限流
解决: 降低 MAX_CONCURRENT 值，或等待后重试
```

## 技术栈

- Python 3.8+
- aiohttp - 异步HTTP客户端
- loguru - 日志管理
- tenacity - 重试机制
- tqdm - 进度条
- python-dotenv - 环境变量管理

## 许可证

MIT License

## 联系方式

如有问题，请查看日志文件或联系开发者。

# 项目总结

## 项目信息

- **项目名称**: DeepSeek知识图谱标注系统
- **创建时间**: 2026-03-09
- **项目路径**: D:\code\EndDesign\DeepseekLabel
- **目标**: 使用DeepSeek API自动标注数据结构课程文本的实体和关系

## 项目结构

```
DeepseekLabel/
├── 核心代码
│   ├── config.py              # 配置管理（路径、API、性能参数）
│   ├── models.py              # 数据模型（Entity、Relation、Annotation）
│   ├── client.py              # DeepSeek API客户端（异步调用、缓存、重试）
│   ├── annotator.py           # 批量标注器（并发处理、断点续传）
│   └── main.py                # 主程序入口（命令行接口）
│
├── 配置文件
│   ├── .env.example           # 环境变量示例
│   ├── requirements.txt       # Python依赖包
│   └── .gitignore            # Git忽略规则
│
├── 启动脚本
│   ├── run.bat               # Windows启动脚本
│   └── run.sh                # Linux/Mac启动脚本
│
├── 文档
│   ├── README.md             # 完整项目文档
│   ├── QUICKSTART.md         # 快速开始指南
│   ├── USAGE.md              # 详细使用说明
│   └── PROJECT_SUMMARY.md    # 本文件
│
├── 测试工具
│   └── test_setup.py         # 配置测试脚本
│
└── 输出目录
    ├── logs/                 # 运行日志（自动创建）
    ├── annotations.json      # 标注结果（自动生成）
    └── annotation_report.txt # 统计报告（自动生成）
```

## 核心功能

### 1. 异步并发处理
- 使用 aiohttp 实现异步HTTP请求
- 支持自定义并发数（默认3，建议2-5）
- 信号量控制并发量，避免API限流

### 2. 断点续传
- 自动保存已处理文件列表
- 中断后重新运行自动跳过已处理文件
- 支持增量标注，节省时间和成本

### 3. 智能重试
- 使用 tenacity 库实现指数退避重试
- 自动处理网络错误、超时、限流
- 最多重试3次，避免无限循环

### 4. 结果缓存
- 内存缓存已处理文本的结果
- 相同文本直接返回缓存，减少API调用
- 缓存大小可配置（默认100条）

### 5. 完善的日志
- 使用 loguru 库管理日志
- 终端显示彩色日志（INFO级别）
- 文件记录详细日志（DEBUG级别）
- 日志自动轮转（500MB）

### 6. 进度显示
- 使用 tqdm 显示实时进度条
- 显示处理速度、剩余时间
- 终端友好的输出格式

### 7. 统计报告
- 自动生成标注统计报告
- 实体类型分布、关系类型分布
- 平均实体数/关系数、处理速度

## 数据模型

### 实体类型（17种）
树形结构、线性结构、图结构、查找算法、排序算法、遍历算法、核心概念、性能指标、存储结构、算法策略、基本操作、数据类型、数据结构、应用系统、课程、复杂度、算法

### 关系类型（28种，7个类别）

**类别1 - 分类关系**: is-a, contains, derived-from, refines-to
**类别2 - 依赖关系**: based-on, depends-on, uses, implemented-by
**类别3 - 性能比较**: time-complexity-compare, space-complexity-compare, stability-compare, optimizes, alternative-to, applicable-to
**类别4 - 教学关系**: prerequisite-for, post-dependency, applied-in
**类别5 - 演变关系**: proposed-in, improves, extended-to, evolves-to
**类别6 - 应用关系**: solves, abstracts-to, equivalent-to
**类别7 - 元知识**: cites, research-hotness, difficulty, learning-order

## 使用流程

### 1. 配置环境
```bash
# 创建 .env 文件
copy .env.example .env

# 编辑 .env，设置API密钥
DEEPSEEK_API_KEY=sk-your-api-key-here
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 测试配置
```bash
python test_setup.py
```

### 4. 运行标注
```bash
# 测试模式（1个文件）
python main.py --test

# 正式运行
python main.py

# 或使用批处理文件
run.bat
```

## 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| --api-key | API密钥 | 从.env读取 |
| --input-dir | 输入目录 | config.py配置 |
| --output-file | 输出文件 | config.py配置 |
| --concurrent | 并发数 | 3 |
| --no-resume | 不续传 | False |
| --test | 测试模式 | False |
| --validate | 验证配置 | False |

## 性能指标

### 处理速度
- 单文件处理时间: 2-5秒
- 并发3时速度: 约0.5-1文件/秒
- 60个文件总时间: 5-10分钟

### 成本估算
- 单文件成本: ¥0.1-0.2
- 60个文件成本: ¥5-10
- 基于DeepSeek定价: 输入¥1/百万tokens，输出¥2/百万tokens

### 资源占用
- 内存: 约100-200MB
- CPU: 低（主要等待网络IO）
- 网络: 取决于并发数和文件大小

## 输出格式

### annotations.json
```json
{
  "metadata": {
    "dataset_name": "数据结构知识图谱数据集",
    "version": "3.0",
    "entity_types": [...],
    "relation_types": {...}
  },
  "annotations": {
    "file_name.txt": {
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

## 技术栈

- **Python 3.8+**: 编程语言
- **aiohttp**: 异步HTTP客户端
- **asyncio**: 异步IO框架
- **loguru**: 日志管理
- **tenacity**: 重试机制
- **tqdm**: 进度条
- **python-dotenv**: 环境变量管理
- **pydantic**: 数据验证（可选）

## 关键特性

✅ **异步并发** - 多文件同时处理，提高效率
✅ **断点续传** - 中断恢复，节省时间和成本
✅ **智能重试** - 自动处理网络错误和限流
✅ **结果缓存** - 减少重复API调用
✅ **进度显示** - 实时查看处理进度
✅ **完善日志** - 详细记录处理过程
✅ **统计报告** - 自动生成标注统计
✅ **类型安全** - 使用dataclass定义数据模型
✅ **配置灵活** - 支持环境变量和命令行参数
✅ **错误处理** - 完善的异常处理机制

## 安全考虑

⚠️ **API密钥安全**
- 使用 .env 文件存储密钥
- .gitignore 忽略 .env 文件
- 不在代码中硬编码密钥

⚠️ **数据备份**
- 自动创建备份文件（带时间戳）
- 建议定期手动备份重要数据

⚠️ **成本控制**
- 测试模式验证配置
- 监控API使用量
- 设置并发数限制

## 扩展性

### 支持其他LLM
修改 `client.py`，实现新的客户端类：
- OpenAI GPT-4
- Anthropic Claude
- 智谱 ChatGLM
- 阿里 Qwen

### 自定义实体/关系类型
修改 `config.py` 中的：
- `ENTITY_TYPES` 列表
- `RELATION_TYPES` 字典
- `RELATION_ALIASES` 映射

### 调整提示词
修改 `client.py` 中的：
- `_build_system_prompt()` 方法
- `_build_user_prompt()` 方法

## 故障排除

### 常见错误

1. **API密钥错误**
   - 检查 .env 文件是否存在
   - 确认API密钥正确且未过期

2. **网络超时**
   - 增加 REQUEST_TIMEOUT 值
   - 降低 MAX_CONCURRENT 值

3. **限流错误**
   - 降低并发数
   - 等待后重试

4. **输入目录不存在**
   - 检查 config.py 中的 INPUT_DIR 路径
   - 确保目录存在且包含txt文件

## 下一步计划

### 短期优化
- [ ] 添加更多测试用例
- [ ] 优化提示词，提高标注质量
- [ ] 支持批量导出为Neo4j格式
- [ ] 添加标注质量评估工具

### 长期规划
- [ ] 支持更多LLM提供商
- [ ] 开发Web界面
- [ ] 支持人工校正和反馈
- [ ] 集成主动学习机制

## 文档索引

- **快速开始**: QUICKSTART.md
- **详细使用**: USAGE.md
- **完整文档**: README.md
- **项目总结**: PROJECT_SUMMARY.md（本文件）

## 联系方式

如有问题或建议，请：
1. 查看文档
2. 运行 `python test_setup.py` 测试配置
3. 查看 `logs/annotator.log` 日志文件

---

**创建时间**: 2026-03-09 23:15
**版本**: v1.0
**状态**: ✅ 已完成，可直接使用

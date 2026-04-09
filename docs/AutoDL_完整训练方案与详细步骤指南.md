# AutoDL 完整训练方案与详细步骤指南

本文档面向本项目（`EndDesign`）的云端训练落地，覆盖以下目标：

- 在 AutoDL 上快速搭建稳定环境（推荐：`PyTorch 2.1.2 + Python 3.10 + CUDA 11.8`）
- 使用 DeepSeek 完成教材标注（支持开发环境硬编码）
- 生成训练数据并训练 NER/关系抽取模型
- 验证训练产物完整性，避免“有配置无权重”
- 提供可复现执行顺序、监控方式与故障排查清单

---

## 1. 目标与交付物

### 1.1 训练目标

- 构建稳定的知识图谱抽取训练流程：标注 -> 数据准备 -> NER 训练 -> RE 训练
- 关系类型统一为 KG14（14 类）
- 输出可用于推理与后续迭代的模型与映射文件

### 1.2 交付物清单

- 标注数据：
  - `pythonProject2/output/txt/merged_deepseek/annotations_merged_deepseek_by_file.json`
  - `pythonProject2/output/txt/merged_deepseek/entity_train_new.json`
  - `pythonProject2/output/txt/merged_deepseek/relation_train_new.json`
- 训练数据：
  - `training_data/entity_train.json` / `entity_val.json` / `entity_test.json`
  - `training_data/relation_train.json` / `relation_val.json` / `relation_test.json`
  - `training_data/entity_vocab.json` / `relation_vocab.json` / `stats.json`
- 模型产物：
  - NER：`models/best_ner_model.pt`
  - RE：`models/kg_relation_model/`（必须包含模型权重）

---

## 2. 推荐基础环境（AutoDL）

### 2.1 推荐镜像配置

- 框架：PyTorch 2.1.2
- Python：3.10（Ubuntu 22.04）
- CUDA：11.8
- GPU：>= 24GB 显存（32GB 更佳）
- CPU：>= 8 vCPU
- 内存：>= 32GB（推荐 64GB+）
- 磁盘：数据盘建议 >= 80GB（当前 50GB 也可运行，但需注意清理）

### 2.2 为什么推荐此组合

- 与项目脚本兼容性高，依赖稳定
- 相比 Python 3.12 / CUDA 13.0，踩坑概率更低
- 对 BERT 类分类任务性能充足

---

## 3. 云端部署与初始化

### 3.1 登录与目录准备

```bash
ssh -p <你的端口> root@<你的主机>
mkdir -p /root/work && cd /root/work
```

### 3.2 拉取项目

```bash
git clone <你的仓库地址> EndDesign
cd EndDesign
```

### 3.3 虚拟环境与依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip

# PyTorch cu118
pip install torch==2.1.2 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 项目核心依赖
pip install transformers==4.40.2 scikit-learn loguru tqdm numpy sentencepiece openai
```

---

## 4. DeepSeek 配置（开发态硬编码）

> 仅开发环境建议硬编码。生产环境建议使用环境变量和密钥管理。

文件：`pythonProject2/deepseek_dev_config.py`

建议内容：

```python
import os

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "你的开发key")
DEEPSEEK_API_BASE = os.environ.get("DEEPSEEK_API_BASE", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
```

并确保 `.gitignore` 含：

```gitignore
pythonProject2/deepseek_dev_config.py
```

---

## 5. 全流程执行顺序（推荐）

> 注意：`start_training.py` 当前默认只跑数据准备 + NER，关系训练步骤是注释状态。  
> 关系模型需单独执行 `train_with_local_model.py`。

### 5.1 步骤 A：教材标注（可选，已有数据可跳过）

```bash
python pythonProject2/annotate_textbooks.py \
  --txt-dir pythonProject2/output/txt/merged_deepseek \
  --output pythonProject2/output/txt/merged_deepseek/annotations_merged_deepseek_by_file.json \
  --ensure-complete \
  --also-export-training \
  --training-output-dir pythonProject2/output/txt/merged_deepseek
```

说明：

- `--ensure-complete`：覆盖已有标注并尽量完整重跑
- 脚本已具备重试、JSON 容错和失败分段回退机制

### 5.2 步骤 B：训练数据准备

```bash
python prepare_training_data.py
```

输出目录：`training_data/`

### 5.3 步骤 C：训练 NER

```bash
python train_ner_model.py
```

### 5.4 步骤 D：训练关系抽取模型（关键）

```bash
python train_with_local_model.py
```

---

## 6. 后台运行与日志监控

### 6.1 后台运行

```bash
nohup python train_with_local_model.py > train_re.out 2>&1 &
nohup python train_ner_model.py > train_ner.out 2>&1 &
```

### 6.2 实时监控

```bash
tail -f train_re.out
tail -f train_ner.out
tail -f logs/training.log
```

### 6.3 TensorBoard（如需）

若平台映射了 `6006` 端口：

```bash
tensorboard --logdir logs --host 0.0.0.0 --port 6006
```

---

## 7. 验收标准（必须通过）

### 7.1 训练数据验收

- `training_data/stats.json` 存在且字段完整
- `training_data/entity_*.json` 与 `relation_*.json` 均存在
- 样本总量非零，类型数量符合预期

### 7.2 RE 模型验收（重点）

目录 `models/kg_relation_model/` 应至少包含：

- `config.json`
- `tokenizer.json`
- `tokenizer_config.json`
- `relation_mapping.json`
- **`model.safetensors` 或 `pytorch_model.bin`（至少一个）**

> 若缺少权重文件，说明训练未产出可用模型，需要排查。

### 7.3 NER 模型验收

- `models/best_ner_model.pt` 存在
- `logs/ner_training.log`（或统一训练日志）中有有效 epoch 记录

---

## 8. 常见问题与排查

### 8.1 关系训练结束但没有权重文件

排查顺序：

1. 查看 `logs/training.log` 末尾是否报错
2. 检查 `OUTPUT_DIR` 路径是否正确
3. 确认磁盘空间是否不足
4. 检查进程是否中途被系统回收

### 8.2 标注阶段频繁 JSON 解析失败

建议：

- 降低 chunk 大小（例如 `--chunk-size 2500`）
- 保持 `--max-retries 3~5`
- 控制并发（`--max-workers 2~3`）避免限流

### 8.3 训练指标低（尤其长尾关系）

建议：

- 先看各类别样本分布，确认极端不平衡
- 在训练脚本中引入类别权重或过采样策略
- 针对 `based-on` / `produces` 等稀有类补数据

### 8.4 显存足够但速度仍慢

建议：

- 提高 batch size（逐步：16 -> 24 -> 32）
- 开启混合精度（fp16/bf16，若脚本支持）
- 增加 DataLoader `num_workers`（如 4~8）

---

## 9. 生产化建议（当前阶段后续）

### 9.1 安全

- 禁止长期硬编码生产 API Key
- 使用环境变量或 Secret 管理
- 限制仓库内密钥文件提交

### 9.2 可复现

- 固定依赖版本（`requirements-lock.txt`）
- 每次训练保存运行参数与 Git commit
- 统一日志和结果归档命名

### 9.3 自动化

- 增加一键脚本：标注 -> 训练 -> 验收 -> 报告
- 增加“产物完整性检查”作为训练收尾 gate

---

## 10. 建议的一键执行模板

你可以创建 `run_all.sh`（Linux）：

```bash
#!/usr/bin/env bash
set -euo pipefail

echo "[1/4] 准备数据"
python prepare_training_data.py

echo "[2/4] 训练 NER"
python train_ner_model.py

echo "[3/4] 训练 RE"
python train_with_local_model.py

echo "[4/4] 验收产物"
test -f models/kg_relation_model/relation_mapping.json
test -f models/best_ner_model.pt
if [ ! -f models/kg_relation_model/model.safetensors ] && [ ! -f models/kg_relation_model/pytorch_model.bin ]; then
  echo "ERROR: 未找到 RE 模型权重文件"
  exit 1
fi

echo "全部完成，产物校验通过。"
```

执行：

```bash
chmod +x run_all.sh
./run_all.sh
```

---

## 11. 最终检查清单（Checklist）

- [ ] 环境版本为 PyTorch 2.1.2 + Python 3.10 + CUDA 11.8
- [ ] DeepSeek 配置可用（开发态可硬编码）
- [ ] 标注文件可读、关系类型已对齐 KG14
- [ ] `training_data/stats.json` 数据量正常
- [ ] NER 模型产物存在
- [ ] RE 模型权重文件存在
- [ ] 日志无致命错误
- [ ] 已备份关键产物（模型 + 映射 + 训练日志）

---

如需进一步增强，可在当前方案上增加：

- 关系类别重加权训练
- 自动评估脚本（按类 F1、混淆矩阵）
- 训练结果报告自动生成（Markdown/HTML）

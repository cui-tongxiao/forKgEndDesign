# 快速使用指南

## 第一步：配置API密钥

1. 打开 `.env.example` 文件
2. 复制内容到新文件 `.env`
3. 将 `DEEPSEEK_API_KEY=your_api_key_here` 替换为你的真实API密钥

**获取API密钥：** https://platform.deepseek.com/api_keys

## 第二步：安装依赖

```bash
cd D:\code\EndDesign\DeepseekLabel
pip install -r requirements.txt
```

## 第三步：验证配置

```bash
python main.py --validate
```

如果看到 "✅ API密钥验证通过"，说明配置成功。

## 第四步：运行标注

### 方式1：使用批处理文件（推荐）

双击 `run.bat` 文件

### 方式2：命令行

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

## 常见问题

### Q1: 提示"请在.env文件中设置DEEPSEEK_API_KEY"

**解决：** 确保已创建 `.env` 文件并设置了正确的API密钥

### Q2: 提示"API密钥无效"

**解决：** 
1. 检查API密钥是否正确
2. 确认API密钥未过期
3. 访问 https://platform.deepseek.com 检查账户状态

### Q3: 处理速度慢

**解决：** 
1. 增加并发数：`python main.py --concurrent 5`
2. 检查网络连接
3. 查看日志文件 `logs/annotator.log`

### Q4: 中途中断了怎么办

**解决：** 直接重新运行，程序会自动跳过已处理的文件（断点续传）

## 输出文件

- **标注结果：** `annotations.json`
- **统计报告：** `annotation_report.txt`
- **运行日志：** `logs/annotator.log`

## 成本估算

处理 60 个文件（约 30,000 字）：
- 预计成本：¥5-10
- 处理时间：5-10 分钟（并发3）

## 技术支持

查看完整文档：`README.md`

# 大模型API接入指南

## 概述
本指南说明如何将大模型API接入到批量标注系统中，实现并发标注。

## 支持的大模型

### 1. OpenAI GPT-4
```python
import openai

openai.api_key = "your-api-key"

def annotate_with_gpt4(text):
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "你是数据结构知识图谱标注专家"},
            {"role": "user", "content": f"请标注以下内容：\n{text}"}
        ]
    )
    return response.choices[0].message.content
```

### 2. Claude (Anthropic)
```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

def annotate_with_claude(text):
    message = client.messages.create(
        model="claude-3-opus-20240229",
        max_tokens=4096,
        messages=[
            {"role": "user", "content": f"请标注以下内容：\n{text}"}
        ]
    )
    return message.content[0].text
```

### 3. ChatGLM (智谱AI)
```python
from zhipuai import ZhipuAI

client = ZhipuAI(api_key="your-api-key")

def annotate_with_chatglm(text):
    response = client.chat.completions.create(
        model="glm-4",
        messages=[
            {"role": "user", "content": f"请标注以下内容：\n{text}"}
        ]
    )
    return response.choices[0].message.content
```

### 4. 通义千问 (阿里云)
```python
import dashscope

def annotate_with_qwen(text):
    response = dashscope.Generation.call(
        model='qwen-max',
        prompt=f"请标注以下内容：\n{text}",
        api_key='your-api-key'
    )
    return response.output.text
```

## 并发标注实现

### 方法1: 多线程
```python
import concurrent.futures
from typing import List

def concurrent_annotate_threading(files: List[str], max_workers=5):
    """使用多线程并发标注"""
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(annotate_file, f): f for f in files}
        results = []
        for future in concurrent.futures.as_completed(futures):
            file_name = futures[future]
            try:
                result = future.result()
                results.append(result)
                print(f"✓ 完成: {file_name}")
            except Exception as e:
                print(f"✗ 失败: {file_name} - {e}")
        return results
```

### 方法2: 异步IO
```python
import asyncio
import aiohttp

async def annotate_file_async(session, file_path, api_url):
    """异步标注单个文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    async with session.post(api_url, json={'text': text}) as response:
        return await response.json()

async def concurrent_annotate_async(files: List[str], api_url: str):
    """使用异步IO并发标注"""
    async with aiohttp.ClientSession() as session:
        tasks = [annotate_file_async(session, f, api_url) for f in files]
        results = await asyncio.gather(*tasks)
        return results

# 运行
# results = asyncio.run(concurrent_annotate_async(files, api_url))
```

### 方法3: 多进程
```python
from multiprocessing import Pool

def concurrent_annotate_multiprocess(files: List[str], num_processes=4):
    """使用多进程并发标注"""
    with Pool(processes=num_processes) as pool:
        results = pool.map(annotate_file, files)
    return results
```

## 完整示例：接入GPT-4并发标注

```python
import openai
import concurrent.futures
import json
from typing import List, Dict

class GPT4Annotator:
    def __init__(self, api_key: str):
        openai.api_key = api_key
        self.model = "gpt-4"
    
    def create_prompt(self, text: str) -> str:
        """创建标注提示词"""
        return f"""
请对以下数据结构教材内容进行知识图谱标注。

文本内容：
{text}

请提取：
1. 实体：包括数据结构、算法、概念、操作等
2. 关系：包括is-a（属于）、contains（包含）、uses（使用）、implemented-by（实现）等

返回JSON格式：
{{
  "entities": [
    {{"name": "栈", "type": "数据结构"}},
    {{"name": "线性表", "type": "数据结构"}}
  ],
  "relations": [
    {{"subject": "栈", "predicate": "is-a", "object": "线性表"}}
  ]
}}
"""
    
    def annotate_text(self, text: str) -> Dict:
        """使用GPT-4标注文本"""
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是数据结构知识图谱标注专家，精通实体识别和关系抽取。"},
                    {"role": "user", "content": self.create_prompt(text)}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            result_text = response.choices[0].message.content
            # 解析JSON结果
            result = json.loads(result_text)
            return result
        except Exception as e:
            print(f"标注失败: {e}")
            return {"entities": [], "relations": []}
    
    def annotate_file(self, file_path: str) -> Dict:
        """标注单个文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # 如果文本太长，分段处理
        max_length = 3000
        if len(text) > max_length:
            chunks = [text[i:i+max_length] for i in range(0, len(text), max_length)]
            all_entities = []
            all_relations = []
            for chunk in chunks:
                result = self.annotate_text(chunk)
                all_entities.extend(result.get('entities', []))
                all_relations.extend(result.get('relations', []))
            return {"entities": all_entities, "relations": all_relations}
        else:
            return self.annotate_text(text)
    
    def batch_annotate_concurrent(self, files: List[str], max_workers=3):
        """并发批量标注"""
        results = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_file = {executor.submit(self.annotate_file, f): f for f in files}
            
            for future in concurrent.futures.as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    result = future.result()
                    results[file_path] = result
                    print(f"✓ 完成: {file_path}")
                except Exception as e:
                    print(f"✗ 失败: {file_path} - {e}")
                    results[file_path] = {"entities": [], "relations": []}
        
        return results

# 使用示例
if __name__ == '__main__':
    # 初始化
    annotator = GPT4Annotator(api_key="your-openai-api-key")
    
    # 要标注的文件列表
    files = [
        'output/txt/page_016_020.txt',
        'output/txt/page_021_025.txt',
        'output/txt/page_026_030.txt',
    ]
    
    # 并发标注（最多3个并发）
    results = annotator.batch_annotate_concurrent(files, max_workers=3)
    
    # 保存结果
    with open('output/txt/gpt4_annotations.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("标注完成！")
```

## 成本估算

### OpenAI GPT-4
- 输入：$0.03 / 1K tokens
- 输出：$0.06 / 1K tokens
- 每页约1000 tokens，标注60页约 $3-5

### Claude 3 Opus
- 输入：$15 / 1M tokens
- 输出：$75 / 1M tokens
- 每页约1000 tokens，标注60页约 $1-2

### ChatGLM-4
- 约 ¥0.1 / 1K tokens
- 标注60页约 ¥6-10

## 注意事项

1. **API限流**：注意各平台的速率限制
2. **错误处理**：添加重试机制
3. **成本控制**：设置最大token数
4. **结果验证**：人工抽查标注质量
5. **数据安全**：注意API使用条款

## 推荐方案

对于你的场景，推荐：
1. **ChatGLM-4**：国内访问快，成本低，中文效果好
2. **并发数**：3-5个，避免触发限流
3. **分批处理**：每批10-15个文件

需要我帮你实现具体的API接入吗？

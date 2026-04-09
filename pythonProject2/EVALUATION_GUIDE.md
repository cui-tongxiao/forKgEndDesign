# 知识图谱构建系统评估实验指南

## 一、实验目标

评估知识图谱构建系统的性能，包括：
- **实体识别**的准确率、召回率、F1值
- **关系抽取**的准确率、召回率、F1值
- **代码识别**的准确率、召回率、F1值

## 二、评估指标定义

### 2.1 基本概念

- **TP (True Positive)**：正确识别的正样本数
- **FP (False Positive)**：错误识别的负样本数（误报）
- **FN (False Negative)**：漏识别的正样本数（漏报）
- **TN (True Negative)**：正确识别的负样本数

### 2.2 评估指标

```
准确率 (Precision) = TP / (TP + FP)
召回率 (Recall) = TP / (TP + FN)
F1值 (F1-Score) = 2 × (Precision × Recall) / (Precision + Recall)
```

**指标含义**：
- **准确率**：识别出的结果中有多少是正确的（质量）
- **召回率**：所有正确结果中识别出了多少（覆盖度）
- **F1值**：准确率和召回率的调和平均（综合指标）

## 三、实验准备

### 3.1 准备标注数据集

#### 步骤1：选择测试样本
从教材中选择具有代表性的文本段落作为测试集。

**建议**：
- 样本数量：20-50个文本段落
- 样本长度：每段100-500字
- 样本类型：涵盖不同章节、不同难度、不同内容类型

**示例文本**：
```
栈是一种线性数据结构，遵循后进先出（LIFO）原则。
栈的基本操作包括入栈（push）和出栈（pop）。
栈可以用数组或链表实现。
```

#### 步骤2：人工标注标准答案

创建标注文件 `data/evaluation/ground_truth.json`：

```json
{
  "samples": [
    {
      "id": "sample_001",
      "text": "栈是一种线性数据结构，遵循后进先出（LIFO）原则。栈的基本操作包括入栈（push）和出栈（pop）。",
      "entities": [
        {
          "text": "栈",
          "type": "线性结构",
          "start": 0,
          "end": 1
        },
        {
          "text": "线性数据结构",
          "type": "结构分类",
          "start": 4,
          "end": 10
        },
        {
          "text": "后进先出",
          "type": "核心概念",
          "start": 13,
          "end": 17
        },
        {
          "text": "LIFO",
          "type": "核心概念",
          "start": 18,
          "end": 22
        },
        {
          "text": "入栈",
          "type": "基本操作",
          "start": 33,
          "end": 35
        },
        {
          "text": "push",
          "type": "基本操作",
          "start": 36,
          "end": 40
        },
        {
          "text": "出栈",
          "type": "基本操作",
          "start": 43,
          "end": 45
        },
        {
          "text": "pop",
          "type": "基本操作",
          "start": 46,
          "end": 49
        }
      ],
      "relations": [
        {
          "subject": "栈",
          "predicate": "is-a",
          "object": "线性数据结构"
        },
        {
          "subject": "栈",
          "predicate": "follows",
          "object": "后进先出"
        },
        {
          "subject": "入栈",
          "predicate": "synonym",
          "object": "push"
        },
        {
          "subject": "出栈",
          "predicate": "synonym",
          "object": "pop"
        }
      ]
    }
  ]
}
```

### 3.2 标注工具和流程

#### 人工标注提示词模板

**实体标注提示词**：
```
请从以下文本中标注所有数据结构相关的实体，并标明实体类型。

文本：
{text}

实体类型包括：
1. 核心概念：基本概念、原理、定义
2. 数据结构：栈、队列、树、图等
3. 算法：排序、查找、遍历等
4. 基本操作：插入、删除、查找等
5. 性能指标：时间复杂度、空间复杂度等
6. 存储实现：顺序存储、链式存储等
7. 应用场景：具体应用领域

请按以下格式输出：
实体文本 | 实体类型 | 起始位置 | 结束位置

示例：
栈 | 线性结构 | 0 | 1
后进先出 | 核心概念 | 13 | 17
```

**关系标注提示词**：
```
请从以下文本中标注实体之间的关系。

文本：
{text}

已识别实体：
{entities}

关系类型包括：
1. is-a：属于关系（如：栈是线性结构）
2. contains：包含关系（如：树包含节点）
3. uses：使用关系（如：算法使用数据结构）
4. implemented-by：实现关系（如：栈由数组实现）
5. prerequisite-for：前置关系（如：学习树需要先学习链表）
6. optimizes：优化关系（如：快速排序优化冒泡排序）
7. synonym：同义词（如：入栈和push）

请按以下格式输出：
主体实体 | 关系类型 | 客体实体

示例：
栈 | is-a | 线性数据结构
入栈 | synonym | push
```

**代码标注提示词**：
```
请从以下文本中标注所有代码片段，并标明代码类型和关联的实体。

文本：
{text}

代码类型包括：
1. function：函数定义
2. code_block：代码块
3. algorithm_code：算法实现
4. pseudo_code：伪代码

请按以下格式输出：
代码内容 | 代码类型 | 关联实体 | 起始位置 | 结束位置

示例：
void push(int x) { stack[++top] = x; } | function | 栈的入栈操作 | 50 | 85
```

### 3.3 标注质量控制

#### 多人标注一致性检查
- 至少2-3人独立标注同一批样本
- 计算标注者间一致性（Cohen's Kappa）
- 对不一致的标注进行讨论和修正

#### 标注规范
创建 `data/evaluation/annotation_rules.md`：

```markdown
# 标注规范

## 实体标注规范

1. **边界确定**：
   - 实体边界应完整，不遗漏修饰词
   - 例如："二叉平衡树"而非"平衡树"

2. **类型选择**：
   - 优先选择最具体的类型
   - 例如："快速排序"标注为"排序算法"而非"算法"

3. **重复实体**：
   - 同一实体在文本中多次出现，每次都要标注

4. **嵌套实体**：
   - 允许嵌套，例如："二叉搜索树"和"搜索树"都标注

## 关系标注规范

1. **显式关系**：
   - 文本中明确表达的关系必须标注
   - 例如："栈是一种线性结构" → is-a关系

2. **隐式关系**：
   - 可以从上下文推断的关系也应标注
   - 例如："栈的入栈操作" → contains关系

3. **关系方向**：
   - 注意关系的方向性
   - 例如：is-a关系从子类指向父类

## 代码标注规范

1. **代码边界**：
   - 完整的函数或代码块
   - 包括函数签名和函数体

2. **代码关联**：
   - 标注代码实现的算法或操作
   - 例如：push函数关联到"栈的入栈操作"
```

## 四、评估脚本实现

### 4.1 创建评估脚本

创建 `09_evaluate_model.py`：

```python
"""
知识图谱构建系统评估脚本
计算实体识别、关系抽取、代码识别的准确率、召回率、F1值
"""

import json
import os
from typing import List, Dict, Tuple, Set

class Evaluator:
    """评估器类"""
    
    def __init__(self, ground_truth_path: str):
        """
        初始化评估器
        
        Args:
            ground_truth_path: 标注数据路径
        """
        with open(ground_truth_path, 'r', encoding='utf-8') as f:
            self.ground_truth = json.load(f)
    
    def evaluate_entities(self, predicted_entities: List[Dict], 
                         ground_truth_entities: List[Dict],
                         match_type: str = 'exact') -> Dict:
        """
        评估实体识别
        
        Args:
            predicted_entities: 预测的实体列表
            ground_truth_entities: 标注的实体列表
            match_type: 匹配类型 ('exact': 精确匹配, 'partial': 部分匹配)
        
        Returns:
            评估结果字典
        """
        if match_type == 'exact':
            # 精确匹配：文本和类型都要匹配
            pred_set = {(e['text'], e['type']) for e in predicted_entities}
            true_set = {(e['text'], e['type']) for e in ground_truth_entities}
        else:
            # 部分匹配：只要文本匹配即可
            pred_set = {e['text'] for e in predicted_entities}
            true_set = {e['text'] for e in ground_truth_entities}
        
        tp = len(pred_set & true_set)  # 正确识别
        fp = len(pred_set - true_set)  # 误报
        fn = len(true_set - pred_set)  # 漏报
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'tp': tp,
            'fp': fp,
            'fn': fn,
            'predicted_count': len(pred_set),
            'ground_truth_count': len(true_set)
        }
    
    def evaluate_relations(self, predicted_relations: List[Dict],
                          ground_truth_relations: List[Dict]) -> Dict:
        """
        评估关系抽取
        
        Args:
            predicted_relations: 预测的关系列表
            ground_truth_relations: 标注的关系列表
        
        Returns:
            评估结果字典
        """
        # 关系三元组匹配
        pred_set = {(r['subject'], r['predicate'], r['object']) 
                   for r in predicted_relations}
        true_set = {(r['subject'], r['predicate'], r['object']) 
                   for r in ground_truth_relations}
        
        tp = len(pred_set & true_set)
        fp = len(pred_set - true_set)
        fn = len(true_set - pred_set)
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'tp': tp,
            'fp': fp,
            'fn': fn,
            'predicted_count': len(pred_set),
            'ground_truth_count': len(true_set)
        }
    
    def evaluate_by_type(self, predicted_entities: List[Dict],
                        ground_truth_entities: List[Dict]) -> Dict:
        """
        按实体类型评估
        
        Args:
            predicted_entities: 预测的实体列表
            ground_truth_entities: 标注的实体列表
        
        Returns:
            各类型的评估结果
        """
        # 按类型分组
        pred_by_type = {}
        true_by_type = {}
        
        for e in predicted_entities:
            entity_type = e['type']
            if entity_type not in pred_by_type:
                pred_by_type[entity_type] = []
            pred_by_type[entity_type].append(e)
        
        for e in ground_truth_entities:
            entity_type = e['type']
            if entity_type not in true_by_type:
                true_by_type[entity_type] = []
            true_by_type[entity_type].append(e)
        
        # 评估每个类型
        results = {}
        all_types = set(pred_by_type.keys()) | set(true_by_type.keys())
        
        for entity_type in all_types:
            pred = pred_by_type.get(entity_type, [])
            true = true_by_type.get(entity_type, [])
            results[entity_type] = self.evaluate_entities(pred, true)
        
        return results
    
    def evaluate_sample(self, sample_id: str, predicted_result: Dict) -> Dict:
        """
        评估单个样本
        
        Args:
            sample_id: 样本ID
            predicted_result: 预测结果
        
        Returns:
            评估结果
        """
        # 查找标注数据
        ground_truth_sample = None
        for sample in self.ground_truth['samples']:
            if sample['id'] == sample_id:
                ground_truth_sample = sample
                break
        
        if not ground_truth_sample:
            raise ValueError(f"找不到样本 {sample_id} 的标注数据")
        
        # 评估实体识别
        entity_exact = self.evaluate_entities(
            predicted_result.get('entities', []),
            ground_truth_sample['entities'],
            match_type='exact'
        )
        
        entity_partial = self.evaluate_entities(
            predicted_result.get('entities', []),
            ground_truth_sample['entities'],
            match_type='partial'
        )
        
        # 评估关系抽取
        relation_result = self.evaluate_relations(
            predicted_result.get('relations', []),
            ground_truth_sample['relations']
        )
        
        # 按类型评估
        entity_by_type = self.evaluate_by_type(
            predicted_result.get('entities', []),
            ground_truth_sample['entities']
        )
        
        return {
            'sample_id': sample_id,
            'entity_exact_match': entity_exact,
            'entity_partial_match': entity_partial,
            'relation': relation_result,
            'entity_by_type': entity_by_type
        }
    
    def evaluate_all(self, predicted_results: Dict) -> Dict:
        """
        评估所有样本
        
        Args:
            predicted_results: 所有样本的预测结果
        
        Returns:
            总体评估结果
        """
        all_results = []
        
        for sample in self.ground_truth['samples']:
            sample_id = sample['id']
            if sample_id in predicted_results:
                result = self.evaluate_sample(sample_id, predicted_results[sample_id])
                all_results.append(result)
        
        # 计算平均指标
        avg_entity_exact = self._average_metrics([r['entity_exact_match'] for r in all_results])
        avg_entity_partial = self._average_metrics([r['entity_partial_match'] for r in all_results])
        avg_relation = self._average_metrics([r['relation'] for r in all_results])
        
        return {
            'sample_count': len(all_results),
            'average_entity_exact_match': avg_entity_exact,
            'average_entity_partial_match': avg_entity_partial,
            'average_relation': avg_relation,
            'detailed_results': all_results
        }
    
    def _average_metrics(self, metrics_list: List[Dict]) -> Dict:
        """计算平均指标"""
        if not metrics_list:
            return {}
        
        avg = {
            'precision': sum(m['precision'] for m in metrics_list) / len(metrics_list),
            'recall': sum(m['recall'] for m in metrics_list) / len(metrics_list),
            'f1': sum(m['f1'] for m in metrics_list) / len(metrics_list),
            'tp': sum(m['tp'] for m in metrics_list),
            'fp': sum(m['fp'] for m in metrics_list),
            'fn': sum(m['fn'] for m in metrics_list)
        }
        
        return avg
    
    def print_results(self, results: Dict):
        """打印评估结果"""
        print("\n" + "="*60)
        print("知识图谱构建系统评估结果")
        print("="*60)
        
        print(f"\n样本数量: {results['sample_count']}")
        
        print("\n【实体识别 - 精确匹配】")
        self._print_metrics(results['average_entity_exact_match'])
        
        print("\n【实体识别 - 部分匹配】")
        self._print_metrics(results['average_entity_partial_match'])
        
        print("\n【关系抽取】")
        self._print_metrics(results['average_relation'])
        
        print("\n" + "="*60)
    
    def _print_metrics(self, metrics: Dict):
        """打印指标"""
        print(f"  准确率 (Precision): {metrics['precision']:.2%}")
        print(f"  召回率 (Recall):    {metrics['recall']:.2%}")
        print(f"  F1值 (F1-Score):    {metrics['f1']:.2%}")
        print(f"  TP: {metrics['tp']}, FP: {metrics['fp']}, FN: {metrics['fn']}")


def run_evaluation():
    """运行评估"""
    from config import BASE_DIR
    from 08_advanced_ner_re import process_text_file, TextProcessor, EntityRecognizer, RelationExtractor, CodeRecognizer
    
    # 加载标注数据
    ground_truth_path = os.path.join(BASE_DIR, 'data', 'evaluation', 'ground_truth.json')
    evaluator = Evaluator(ground_truth_path)
    
    # 初始化处理器
    processor = TextProcessor()
    entity_recognizer = EntityRecognizer()
    relation_extractor = RelationExtractor()
    code_recognizer = CodeRecognizer()
    
    # 处理测试样本
    predicted_results = {}
    
    for sample in evaluator.ground_truth['samples']:
        sample_id = sample['id']
        text = sample['text']
        
        # 保存临时文件
        temp_file = os.path.join(BASE_DIR, 'temp_eval.txt')
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(text)
        
        # 处理文本
        result = process_text_file(temp_file, processor, entity_recognizer, 
                                   relation_extractor, code_recognizer)
        
        predicted_results[sample_id] = {
            'entities': result['entities'],
            'relations': result['triples']
        }
        
        # 删除临时文件
        os.remove(temp_file)
    
    # 评估
    results = evaluator.evaluate_all(predicted_results)
    
    # 打印结果
    evaluator.print_results(results)
    
    # 保存结果
    output_path = os.path.join(BASE_DIR, 'output', 'json', 'evaluation_results.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n评估结果已保存到: {output_path}")


if __name__ == '__main__':
    run_evaluation()
```

## 五、实验步骤

### 步骤1：准备标注数据

```bash
# 创建评估数据目录
mkdir -p data/evaluation

# 创建标注文件
# 手工编辑 data/evaluation/ground_truth.json
```

### 步骤2：运行评估脚本

```bash
python 09_evaluate_model.py
```

### 步骤3：分析结果

查看输出结果：
- 控制台输出：实时查看评估指标
- JSON文件：`output/json/evaluation_results.json`

### 步骤4：错误分析

分析误报（FP）和漏报（FN）：
```python
# 查看误报的实体
fp_entities = predicted_set - ground_truth_set

# 查看漏报的实体
fn_entities = ground_truth_set - predicted_set
```

## 六、实验设计建议

### 6.1 对比实验

**实验1：不同策略对比**
- 仅使用模式匹配
- 仅使用词典匹配
- 多策略融合

**实验2：参数调优**
- 调整部分匹配的阈值
- 调整共现窗口大小
- 调整置信度阈值

**实验3：不同数据集对比**
- 简单文本（定义、概念）
- 复杂文本（算法描述、代码）
- 混合文本

### 6.2 消融实验

逐步移除某个策略，观察性能变化：
1. 完整系统
2. 移除部分匹配策略
3. 移除共现分析策略
4. 移除定义模式策略

### 6.3 跨领域测试

在其他领域测试系统泛化能力：
- 操作系统教材
- 计算机网络教材
- 数据库教材

## 七、结果分析模板

### 7.1 结果报告模板

```markdown
# 知识图谱构建系统评估报告

## 实验设置
- 测试样本数：XX个
- 样本来源：数据结构教材第X-X章
- 标注人员：XX人
- 标注一致性：Cohen's Kappa = X.XX

## 实验结果

### 实体识别
| 匹配方式 | 准确率 | 召回率 | F1值 |
|---------|--------|--------|------|
| 精确匹配 | XX.X%  | XX.X%  | XX.X% |
| 部分匹配 | XX.X%  | XX.X%  | XX.X% |

### 关系抽取
| 指标 | 数值 |
|-----|------|
| 准确率 | XX.X% |
| 召回率 | XX.X% |
| F1值   | XX.X% |

### 按实体类型分析
| 实体类型 | 准确率 | 召回率 | F1值 |
|---------|--------|--------|------|
| 核心概念 | XX.X%  | XX.X%  | XX.X% |
| 数据结构 | XX.X%  | XX.X%  | XX.X% |
| 算法     | XX.X%  | XX.X%  | XX.X% |

## 错误分析

### 常见误报（FP）
1. 误报类型1：描述...
2. 误报类型2：描述...

### 常见漏报（FN）
1. 漏报类型1：描述...
2. 漏报类型2：描述...

## 改进建议
1. 建议1...
2. 建议2...
```

## 八、注意事项

1. **标注质量**：标注质量直接影响评估结果，需要多人标注并检查一致性
2. **样本代表性**：测试样本应覆盖不同类型的文本
3. **评估指标选择**：根据应用场景选择合适的评估指标
4. **错误分析**：不仅要看整体指标，还要分析具体错误类型
5. **迭代改进**：根据评估结果不断优化系统

## 九、参考资料

- [信息抽取评估方法](https://en.wikipedia.org/wiki/Precision_and_recall)
- [知识图谱构建评估标准](https://www.aclweb.org/)
- [实体识别评估工具](https://github.com/chakki-works/seqeval)

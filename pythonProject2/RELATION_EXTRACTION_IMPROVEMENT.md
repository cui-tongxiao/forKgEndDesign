# 关系抽取改进策略

## 当前问题分析

### 实验结果
- **关系抽取F1**: 0.07%（准确率0.04%，召回率0.67%）
- **仅识别出2个正确关系**，误识别4340个
- **主要问题**：
  1. 准确率极低（大量误识别）
  2. 召回率也很低（漏识别大量关系）
  3. 现有策略效果不佳

### 当前实现的策略
代码中已实现3种策略：
1. **基于模式匹配**：使用正则表达式匹配关系模式
2. **基于实体共现**：同一句子中的实体建立关系
3. **基于定义模式**：识别"X是Y"、"X包含Y"等

## 改进策略（按优先级排序）

### 🔥 策略1：优化模式匹配规则（立即可行）

#### 1.1 增强关系模式库
```python
# 当前问题：relation_patterns.txt 规则不够精确
# 改进方案：
```

**具体改进**：
- 添加更多领域特定的关系模式
- 使用更精确的正则表达式（减少误匹配）
- 添加否定模式（排除不应匹配的情况）

**示例模式**：
```
# 层次关系
is-a | 属于 | (.+?)(是|属于)一种(.+?)[，。；]
contains | 包含 | (.+?)(包括|包含|由.*?组成)(.+?)[，。；]

# 实现关系
implemented-by | 实现于 | (.+?)(采用|使用|通过)(.+?)(实现|存储)[，。；]
uses | 使用 | (.+?)(使用|利用|调用)(.+?)[，。；]

# 性能关系
time-complexity-compare | 时间复杂度对比 | (.+?)的时间复杂度(为|是)(.+?)[，。；]
optimizes | 优化 | (.+?)(优化|改进)了?(.+?)[，。；]

# 前置关系
prerequisite-for | 前置支撑 | 学习(.+?)需要先掌握(.+?)[，。；]
```

#### 1.2 添加上下文约束
```python
def extract_with_context(self, text, entities):
    """带上下文约束的关系抽取"""
    triples = []
    
    for rel_info in self.patterns:
        pattern = rel_info['pattern']
        for match in pattern.finditer(text):
            # 获取匹配的上下文（前后50字符）
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            context = text[start:end]
            
            # 上下文验证
            if self._validate_context(context, rel_info['key']):
                # 提取实体并验证
                subject, object_ = self._extract_entities(match, entities)
                if subject and object_:
                    triples.append({...})
    
    return triples

def _validate_context(self, context, relation_type):
    """验证上下文是否支持该关系"""
    # 排除否定词
    negative_words = ['不是', '不属于', '不包含', '不使用']
    if any(word in context for word in negative_words):
        return False
    
    # 关系特定的验证
    if relation_type == 'is-a':
        # "是"关系需要确认不是疑问句
        if '吗' in context or '？' in context:
            return False
    
    return True
```

### 🔥 策略2：基于依存句法分析（中等难度）

#### 2.1 使用LTP或HanLP进行句法分析
```python
# 安装：pip install ltp
from ltp import LTP

class DependencyRelationExtractor:
    def __init__(self):
        self.ltp = LTP()
    
    def extract_by_dependency(self, text, entities):
        """基于依存句法的关系抽取"""
        triples = []
        
        # 分句
        sentences = self.ltp.sent_split([text])
        
        for sent in sentences[0]:
            # 分词、词性标注、依存句法分析
            seg, hidden = self.ltp.seg([sent])
            pos = self.ltp.pos(hidden)
            dep = self.ltp.dep(hidden)
            
            # 提取依存关系
            for i, (word, pos_tag, (head, rel)) in enumerate(zip(seg[0], pos[0], dep[0])):
                # 主谓宾结构 -> is-a关系
                if rel == 'SBV':  # 主谓关系
                    subject = word
                    predicate_idx = head - 1
                    # 查找宾语
                    for j, (w, p, (h, r)) in enumerate(zip(seg[0], pos[0], dep[0])):
                        if r == 'VOB' and h == head:  # 动宾关系
                            object_ = w
                            triples.append({
                                'subject': subject,
                                'predicate': 'is-a',
                                'object': object_,
                                'method': 'dependency'
                            })
        
        return triples
```

### 🔥 策略3：基于实体类型约束（立即可行）

#### 3.1 定义合法的实体类型组合
```python
class TypeConstrainedExtractor:
    def __init__(self):
        # 定义每种关系允许的实体类型组合
        self.type_constraints = {
            'is-a': [
                ('树形结构', '树形结构'),  # 二叉树 is-a 树
                ('线性结构', '线性结构'),  # 栈 is-a 线性表
                ('排序算法', '排序算法'),  # 快速排序 is-a 内部排序
            ],
            'implemented-by': [
                ('线性结构', '存储结构'),  # 线性表 implemented-by 顺序存储
                ('树形结构', '存储结构'),
                ('算法', '数据结构'),
            ],
            'uses': [
                ('算法', '数据结构'),      # 算法 uses 栈
                ('算法', '算法策略'),      # 快速排序 uses 递归
                ('存储结构', '存储结构'),
            ],
            'has-property': [
                ('算法', '性能指标'),      # 快速排序 has-property 时间复杂度
                ('数据结构', '性能指标'),
            ],
            'time-complexity-compare': [
                ('算法', '算法'),          # 快速排序 compare 冒泡排序
            ],
        }
    
    def is_valid_relation(self, subject_type, relation, object_type):
        """检查关系是否符合类型约束"""
        if relation not in self.type_constraints:
            return True  # 未定义约束的关系允许通过
        
        allowed_types = self.type_constraints[relation]
        return (subject_type, object_type) in allowed_types
    
    def extract_with_type_constraint(self, text, entities):
        """带类型约束的关系抽取"""
        triples = []
        
        # 先用现有方法抽取候选关系
        candidates = self._extract_candidates(text, entities)
        
        # 过滤不符合类型约束的关系
        for triple in candidates:
            if self.is_valid_relation(
                triple['subject_type'],
                triple['predicate'],
                triple['object_type']
            ):
                triples.append(triple)
        
        return triples
```

### 🔥 策略4：基于距离和窗口的关系抽取（立即可行）

#### 4.1 限制实体间距离
```python
def extract_by_distance(self, text, entities):
    """基于距离的关系抽取"""
    triples = []
    
    # 按位置排序实体
    sorted_entities = sorted(entities, key=lambda e: e['start'])
    
    for i in range(len(sorted_entities)):
        for j in range(i + 1, len(sorted_entities)):
            e1 = sorted_entities[i]
            e2 = sorted_entities[j]
            
            # 计算实体间距离
            distance = e2['start'] - e1['end']
            
            # 只处理距离在合理范围内的实体对（如50字符内）
            if distance > 50:
                break  # 后续实体距离更远，直接跳出
            
            # 提取实体间的文本
            between_text = text[e1['end']:e2['start']]
            
            # 根据中间文本推断关系
            relation = self._infer_relation_from_text(
                e1, e2, between_text
            )
            
            if relation:
                triples.append({
                    'subject': e1['text'],
                    'subject_type': e1['entity_type'],
                    'predicate': relation['key'],
                    'object': e2['text'],
                    'object_type': e2['entity_type'],
                    'distance': distance,
                    'method': 'distance'
                })
    
    return triples

def _infer_relation_from_text(self, e1, e2, between_text):
    """从实体间文本推断关系"""
    # 定义关键词到关系的映射
    keyword_to_relation = {
        '是': {'key': 'is-a', 'name': '属于'},
        '属于': {'key': 'is-a', 'name': '属于'},
        '包含': {'key': 'contains', 'name': '包含'},
        '包括': {'key': 'contains', 'name': '包含'},
        '使用': {'key': 'uses', 'name': '使用'},
        '采用': {'key': 'uses', 'name': '使用'},
        '基于': {'key': 'based-on', 'name': '基于'},
        '实现': {'key': 'implemented-by', 'name': '实现于'},
        '优化': {'key': 'optimizes', 'name': '优化'},
        '改进': {'key': 'improves', 'name': '改进'},
    }
    
    for keyword, relation in keyword_to_relation.items():
        if keyword in between_text:
            return relation
    
    return None
```

### 🔥 策略5：基于标注数据的监督学习（长期方案）

#### 5.1 使用标注数据训练分类器
```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
import numpy as np

class SupervisedRelationExtractor:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000)
        self.classifier = RandomForestClassifier(n_estimators=100)
        self.relation_types = []
    
    def train(self, annotations):
        """使用标注数据训练"""
        X = []  # 特征
        y = []  # 标签
        
        for filename, data in annotations.items():
            text = self._load_text(filename)
            entities = {e['text']: e for e in data['entities']}
            
            for relation in data['relations']:
                subject = relation['subject']
                object_ = relation['object']
                predicate = relation['predicate']
                
                # 提取特征
                features = self._extract_features(
                    text, subject, object_, entities
                )
                X.append(features)
                y.append(predicate)
        
        # 训练
        self.relation_types = list(set(y))
        X_vec = self.vectorizer.fit_transform([' '.join(f) for f in X])
        self.classifier.fit(X_vec, y)
    
    def _extract_features(self, text, subject, object_, entities):
        """提取关系特征"""
        features = []
        
        # 1. 实体类型特征
        subject_type = entities[subject]['type']
        object_type = entities[object_]['type']
        features.append(f'subj_type:{subject_type}')
        features.append(f'obj_type:{object_type}')
        features.append(f'type_pair:{subject_type}_{object_type}')
        
        # 2. 实体间文本特征
        subj_pos = text.find(subject)
        obj_pos = text.find(object_)
        if subj_pos != -1 and obj_pos != -1:
            start = min(subj_pos, obj_pos)
            end = max(subj_pos + len(subject), obj_pos + len(object_))
            between = text[start:end]
            
            # 提取关键词
            keywords = ['是', '属于', '包含', '使用', '基于', '实现']
            for kw in keywords:
                if kw in between:
                    features.append(f'keyword:{kw}')
        
        # 3. 距离特征
        distance = abs(obj_pos - subj_pos)
        features.append(f'distance:{distance//10*10}')  # 距离分桶
        
        return features
    
    def predict(self, text, entities):
        """预测关系"""
        triples = []
        
        # 生成所有可能的实体对
        for i in range(len(entities)):
            for j in range(i + 1, len(entities)):
                e1 = entities[i]
                e2 = entities[j]
                
                # 提取特征
                features = self._extract_features(
                    text, e1['text'], e2['text'],
                    {e['text']: e for e in entities}
                )
                
                # 预测
                X = self.vectorizer.transform([' '.join(features)])
                pred = self.classifier.predict(X)[0]
                prob = self.classifier.predict_proba(X)[0].max()
                
                # 只保留高置信度的预测
                if prob > 0.6:
                    triples.append({
                        'subject': e1['text'],
                        'predicate': pred,
                        'object': e2['text'],
                        'confidence': prob,
                        'method': 'supervised'
                    })
        
        return triples
```

### 🔥 策略6：基于预训练模型（深度学习方案）

#### 6.1 使用BERT进行关系分类
```python
# 需要安装：pip install transformers torch
from transformers import BertTokenizer, BertForSequenceClassification
import torch

class BERTRelationExtractor:
    def __init__(self, model_name='bert-base-chinese'):
        self.tokenizer = BertTokenizer.from_pretrained(model_name)
        self.model = BertForSequenceClassification.from_pretrained(
            model_name,
            num_labels=28  # 28种关系类型
        )
    
    def fine_tune(self, annotations):
        """使用标注数据微调BERT"""
        # 准备训练数据
        train_texts = []
        train_labels = []
        
        for filename, data in annotations.items():
            text = self._load_text(filename)
            
            for relation in data['relations']:
                # 构造输入：[CLS] subject [SEP] object [SEP] context
                input_text = f"{relation['subject']} [SEP] {relation['object']}"
                train_texts.append(input_text)
                train_labels.append(self._relation_to_id(relation['predicate']))
        
        # 训练（简化版）
        # 实际应使用Trainer API
        pass
    
    def predict(self, text, entities):
        """预测关系"""
        triples = []
        
        for i in range(len(entities)):
            for j in range(i + 1, len(entities)):
                e1 = entities[i]
                e2 = entities[j]
                
                # 构造输入
                input_text = f"{e1['text']} [SEP] {e2['text']}"
                inputs = self.tokenizer(
                    input_text,
                    return_tensors='pt',
                    padding=True,
                    truncation=True
                )
                
                # 预测
                with torch.no_grad():
                    outputs = self.model(**inputs)
                    probs = torch.softmax(outputs.logits, dim=1)
                    pred_id = torch.argmax(probs, dim=1).item()
                    confidence = probs[0][pred_id].item()
                
                if confidence > 0.7:
                    triples.append({
                        'subject': e1['text'],
                        'predicate': self._id_to_relation(pred_id),
                        'object': e2['text'],
                        'confidence': confidence,
                        'method': 'bert'
                    })
        
        return triples
```

### 🔥 策略7：集成多种策略（推荐）

#### 7.1 投票机制
```python
class EnsembleRelationExtractor:
    def __init__(self):
        self.extractors = [
            PatternExtractor(),
            DependencyExtractor(),
            DistanceExtractor(),
            TypeConstrainedExtractor(),
        ]
    
    def extract(self, text, entities):
        """集成多种策略"""
        all_triples = []
        
        # 收集所有策略的结果
        for extractor in self.extractors:
            triples = extractor.extract(text, entities)
            all_triples.extend(triples)
        
        # 投票：相同的三元组出现次数越多，置信度越高
        triple_votes = {}
        for triple in all_triples:
            key = (triple['subject'], triple['predicate'], triple['object'])
            if key not in triple_votes:
                triple_votes[key] = {
                    'triple': triple,
                    'votes': 0,
                    'methods': []
                }
            triple_votes[key]['votes'] += 1
            triple_votes[key]['methods'].append(triple.get('method', 'unknown'))
        
        # 过滤：只保留至少2个策略支持的关系
        result = []
        for key, info in triple_votes.items():
            if info['votes'] >= 2:
                triple = info['triple']
                triple['confidence'] = info['votes'] / len(self.extractors)
                triple['supporting_methods'] = info['methods']
                result.append(triple)
        
        return result
```

## 实施建议

### 短期（1-2周）
1. ✅ **优化模式匹配规则**（策略1）
   - 重写relation_patterns.txt，增加100+条精确规则
   - 添加否定模式和上下文验证
   
2. ✅ **实现类型约束**（策略3）
   - 定义28种关系的合法类型组合
   - 过滤不合理的关系

3. ✅ **实现距离约束**（策略4）
   - 限制实体间距离在50字符内
   - 根据中间文本推断关系

### 中期（2-4周）
4. ✅ **集成LTP句法分析**（策略2）
   - 安装LTP：`pip install ltp`
   - 实现基于依存句法的关系抽取

5. ✅ **实现集成策略**（策略7）
   - 组合多种策略
   - 使用投票机制提高准确率

### 长期（1-2月）
6. ✅ **训练监督学习模型**（策略5）
   - 使用现有294个实体、283个关系的标注数据
   - 训练随机森林或SVM分类器

7. ✅ **微调BERT模型**（策略6）
   - 使用chinese-bert-wwm
   - 在标注数据上微调

## 预期效果

| 策略 | 预期F1提升 | 实施难度 | 时间成本 |
|------|-----------|---------|---------|
| 策略1：优化模式 | +5-10% | 低 | 1周 |
| 策略3：类型约束 | +3-5% | 低 | 3天 |
| 策略4：距离约束 | +2-4% | 低 | 2天 |
| 策略2：句法分析 | +10-15% | 中 | 2周 |
| 策略7：集成策略 | +15-20% | 中 | 2周 |
| 策略5：监督学习 | +20-30% | 高 | 1月 |
| 策略6：BERT | +30-40% | 高 | 2月 |

## 立即可执行的改进

### 修改relation_patterns.txt
```bash
# 添加更多精确的关系模式
is-a | 属于 | ([^，。；]{2,20})(是|属于)一种([^，。；]{2,20})[，。；]
contains | 包含 | ([^，。；]{2,20})(包括|包含|由)([^，。；]{2,20})(组成|构成)[，。；]
implemented-by | 实现于 | ([^，。；]{2,20})(采用|使用|通过)([^，。；]{2,20})(实现|存储|表示)[，。；]
uses | 使用 | ([^，。；]{2,20})(使用|利用|调用|借助)([^，。；]{2,20})[，。；]
based-on | 基于 | ([^，。；]{2,20})(基于|建立在|依赖于)([^，。；]{2,20})[，。；]
optimizes | 优化 | ([^，。；]{2,20})(优化|改进)了?([^，。；]{2,20})[，。；]
time-complexity-compare | 时间复杂度对比 | ([^，。；]{2,20})的时间复杂度(为|是|优于|劣于)([^，。；]{2,20})[，。；]
prerequisite-for | 前置支撑 | (学习|掌握)([^，。；]{2,20})(需要|要求)(先|首先)(学习|掌握)([^，。；]{2,20})[，。；]
```

### 修改RelationExtractor类
在`08_advanced_ner_re.py`中添加类型约束和距离约束的代码。

---

**总结**：建议优先实施策略1、3、4（1-2周可完成），预期可将F1从0.07%提升到10-15%。然后逐步实施策略2、7，最终考虑策略5、6。

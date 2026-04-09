"""
增强版命名实体识别和关系抽取脚本
支持中英文分词、实体识别、关系抽取，并存储到Neo4j
"""
# ========== 新增：屏蔽弃用警告 ==========
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="jieba._compat")
# ========== 原有代码 ==========

import os
import re
import json
import jieba
import jieba.posseg as pseg
from config import TXT_DIR, JSON_DIR, BASE_DIR

# 尝试导入英文处理库
try:
    import nltk
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.tag import pos_tag
    NLTK_AVAILABLE = True
    # 下载必要的nltk数据（首次运行需要）
    def download_nltk_resource(resource_name, show_message=False):
        """下载NLTK资源"""
        try:
            # 先尝试查找是否已存在
            nltk.data.find(f'tokenizers/{resource_name}')
            return True
        except LookupError:
            try:
                nltk.data.find(f'taggers/{resource_name}')
                return True
            except LookupError:
                pass
        
        # 如果不存在，尝试下载
        try:
            nltk.download(resource_name, quiet=True)
            if show_message:
                print(f'[INFO] 已下载NLTK资源: {resource_name}')
            return True
        except Exception as e:
            if show_message:
                print(f'[WARN] 下载NLTK资源失败 {resource_name}: {e}')
            return False
    
    # 下载必需的NLTK资源
    download_nltk_resource('punkt', show_message=True)
    download_nltk_resource('punkt_tab', show_message=True)
    download_nltk_resource('averaged_perceptron_tagger', show_message=True)
    download_nltk_resource('averaged_perceptron_tagger_eng', show_message=True)
except ImportError:
    NLTK_AVAILABLE = False
    print('[WARN] NLTK未安装，将仅使用jieba进行中文处理')

try:
    import spacy
    SPACY_AVAILABLE = True
    # 尝试加载英文模型
    try:
        nlp_en = spacy.load("en_core_web_sm")
    except OSError:
        print('[WARN] spaCy英文模型未安装，将使用NLTK作为备选')
        nlp_en = None
except ImportError:
    SPACY_AVAILABLE = False
    nlp_en = None

# 尝试导入Neo4j
try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False
    print('[WARN] Neo4j驱动未安装，将仅保存JSON文件')


class TextProcessor:
    """文本处理器：分词和标注"""
    
    def __init__(self):
        # 加载jieba自定义词典
        dict_path = os.path.join(BASE_DIR, 'data', 'user_dict.txt')
        if os.path.exists(dict_path):
            jieba.load_userdict(dict_path)
            print(f'[OK] 已加载自定义词典: {dict_path}')
        
        # 加载停用词
        self.stopwords = self._load_stopwords()
        
        # 加载同义词表
        self.synonyms = self._load_synonyms()
    
    def _load_stopwords(self):
        """加载停用词表"""
        stopwords = set()
        stopwords_path = os.path.join(BASE_DIR, 'data', 'stopwords.txt')
        if os.path.exists(stopwords_path):
            with open(stopwords_path, 'r', encoding='utf-8') as f:
                for line in f:
                    word = line.strip()
                    if word and not word.startswith('#'):
                        stopwords.add(word)
        return stopwords
    
    def _load_synonyms(self):
        """加载同义词表"""
        synonyms = {}
        synonyms_path = os.path.join(BASE_DIR, 'data', 'synonyms.txt')
        if os.path.exists(synonyms_path):
            with open(synonyms_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = line.split('|')
                        if len(parts) >= 2:
                            standard = parts[0].strip()
                            for synonym in parts[1:]:
                                synonyms[synonym.strip()] = standard
        return synonyms
    
    def normalize_entity(self, entity):
        """实体名称归一化（同义词处理）"""
        return self.synonyms.get(entity, entity)
    
    def segment_chinese(self, text):
        """中文分词和词性标注"""
        # 使用jieba进行分词和词性标注
        words = pseg.cut(text)
        result = []
        for word, flag in words:
            if word.strip() and word not in self.stopwords:
                result.append({
                    'word': word.strip(),
                    'pos': flag,
                    'normalized': self.normalize_entity(word.strip())
                })
        return result
    
    def segment_english(self, text):
        """英文分词和词性标注"""
        if SPACY_AVAILABLE and nlp_en:
            # 使用spaCy
            try:
                doc = nlp_en(text)
                result = []
                for token in doc:
                    if not token.is_stop and not token.is_punct:
                        result.append({
                            'word': token.text,
                            'pos': token.pos_,
                            'lemma': token.lemma_
                        })
                return result
            except Exception as e:
                print(f'[WARN] spaCy处理失败，使用备选方案: {e}')
        
        if NLTK_AVAILABLE:
            # 使用NLTK
            try:
                tokens = word_tokenize(text)
                try:
                    tagged = pos_tag(tokens)
                except (LookupError, OSError) as le:
                    # 如果词性标注器缺失，尝试下载
                    error_msg = str(le)
                    if 'averaged_perceptron_tagger' in error_msg or 'averaged_perceptron_tagger_eng' in error_msg:
                        try:
                            nltk.download('averaged_perceptron_tagger_eng', quiet=True)
                            tagged = pos_tag(tokens)  # 重试
                        except:
                            # 如果仍然失败，使用简单标注
                            tagged = [(word, 'UNK') for word in tokens]
                    else:
                        # 其他错误，使用简单标注
                        tagged = [(word, 'UNK') for word in tokens]
                
                result = []
                for word, pos in tagged:
                    if word.isalnum():  # 只保留字母数字
                        result.append({
                            'word': word,
                            'pos': pos,
                            'lemma': word.lower()
                        })
                return result
            except Exception as e:
                # 静默降级，不打印错误（已在初始化时下载）
                pass
        
        # 简单分词（备选方案）
        words = re.findall(r'\b[a-zA-Z]+\b', text)
        return [{'word': w, 'pos': 'UNK', 'lemma': w.lower()} for w in words]
    
    def segment_mixed(self, text):
        """中英文混合文本分词"""
        # 分离中英文部分
        chinese_parts = re.findall(r'[\u4e00-\u9fa5]+', text)
        english_parts = re.findall(r'[a-zA-Z]+', text)
        
        chinese_seg = []
        for part in chinese_parts:
            chinese_seg.extend(self.segment_chinese(part))
        
        english_seg = []
        for part in english_parts:
            english_seg.extend(self.segment_english(part))
        
        return chinese_seg + english_seg


class EntityRecognizer:
    """实体识别器"""
    
    def __init__(self):
        self.patterns = self._load_entity_patterns()
        self.entity_mapping = self._load_entity_mapping()
        self.entity_dict = self._load_entity_dictionary()  # 新增：加载实体词典
    
    def _load_entity_patterns(self):
        """加载实体识别规则"""
        patterns = {}
        patterns_path = os.path.join(BASE_DIR, 'data', 'entity_patterns.txt')
        if os.path.exists(patterns_path):
            with open(patterns_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # 使用split('|', 2)只分割前两个|，第三个|之后的所有内容作为模式字符串
                        parts = [p.strip() for p in line.split('|', 2)]
                        if len(parts) >= 3:
                            entity_id = parts[0].strip()
                            entity_type = parts[1].strip()
                            pattern_str = parts[2].strip()
                            try:
                                patterns[entity_id] = {
                                    'type': entity_type,
                                    'pattern': re.compile(pattern_str),
                                    'id': entity_id
                                }
                            except re.error as e:
                                print(f'[WARN] 实体模式编译失败 {entity_id} (第{line_num}行): {pattern_str[:50] if len(pattern_str) > 50 else pattern_str}... 错误: {e}')
        return patterns
    
    def _load_entity_mapping(self):
        """加载实体类型映射表"""
        mapping = {}
        mapping_path = os.path.join(BASE_DIR, 'data', 'entity_type_mapping.txt')
        if os.path.exists(mapping_path):
            with open(mapping_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = [p.strip() for p in line.split('|')]
                        if len(parts) >= 4:
                            recognized = parts[0].strip()
                            standard = parts[1].strip()
                            entity_id = parts[2].strip()
                            entity_type = parts[3].strip()
                            mapping[recognized] = {
                                'standard': standard,
                                'entity_id': entity_id,
                                'entity_type': entity_type
                            }
        return mapping
    
    def _load_entity_dictionary(self):
        """从多个来源加载实体词典"""
        entity_dict = {}
        
        # 1. 从EntityType.txt加载所有示例实体
        entity_type_path = os.path.join(BASE_DIR, 'EntityType.txt')
        if os.path.exists(entity_type_path):
            with open(entity_type_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = [p.strip() for p in line.split('|')]
                        if len(parts) >= 5:
                            entity_id = parts[0]
                            entity_type = parts[3]
                            examples = parts[4].split(',')
                            for example in examples:
                                example = example.strip()
                                if example:
                                    entity_dict[example] = {
                                        'entity_id': entity_id,
                                        'entity_type': entity_type
                                    }
        
        # 2. 从user_dict.txt加载专业术语
        user_dict_path = os.path.join(BASE_DIR, 'data', 'user_dict.txt')
        if os.path.exists(user_dict_path):
            with open(user_dict_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = line.split()
                        if len(parts) >= 1:
                            term = parts[0]
                            if term not in entity_dict:
                                # 根据术语特征推断类型
                                entity_type = self._infer_entity_type(term)
                                entity_dict[term] = {
                                    'entity_id': '',
                                    'entity_type': entity_type
                                }
        
        # 3. 从synonyms.txt加载同义词（标准名称已在上面加载）
        synonyms_path = os.path.join(BASE_DIR, 'data', 'synonyms.txt')
        if os.path.exists(synonyms_path):
            with open(synonyms_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = line.split('|')
                        if len(parts) >= 2:
                            standard = parts[0].strip()
                            # 如果标准名称在词典中，同义词继承其信息
                            if standard in entity_dict:
                                for synonym in parts[1:]:
                                    synonym = synonym.strip()
                                    if synonym and synonym not in entity_dict:
                                        entity_dict[synonym] = entity_dict[standard].copy()
        
        return entity_dict
    
    def _infer_entity_type(self, term):
        """根据术语特征推断实体类型"""
        # 简单的启发式规则
        if any(x in term for x in ['排序', '查找', '匹配', '算法']):
            return '算法类'
        elif any(x in term for x in ['树', '图', '表', '栈', '队列', '链表']):
            if '树' in term:
                return '树形结构'
            elif '图' in term:
                return '图形结构'
            else:
                return '线性结构'
        elif any(x in term for x in ['存储', '结构']):
            return '存储结构'
        return '核心概念'
    
    def recognize(self, text):
        """识别文本中的实体（多策略融合）"""
        entities = []
        
        # 策略1: 基于正则规则匹配
        for entity_id, pattern_info in self.patterns.items():
            pattern = pattern_info['pattern']
            for match in pattern.finditer(text):
                entity_text = match.group()
                # 检查实体映射
                if entity_text in self.entity_mapping:
                    mapped = self.entity_mapping[entity_text]
                    entities.append({
                        'text': mapped['standard'],
                        'original': entity_text,
                        'entity_id': mapped['entity_id'],
                        'entity_type': mapped['entity_type'],
                        'start': match.start(),
                        'end': match.end(),
                        'method': 'pattern'
                    })
                else:
                    entities.append({
                        'text': entity_text,
                        'original': entity_text,
                        'entity_id': entity_id,
                        'entity_type': pattern_info['type'],
                        'start': match.start(),
                        'end': match.end(),
                        'method': 'pattern'
                    })
        
        # 策略2: 基于词典的精确匹配（新增）
        for entity_text, entity_info in self.entity_dict.items():
            if len(entity_text) >= 2:  # 只处理长度>=2的实体
                # 使用正则查找所有出现位置（转义特殊字符）
                try:
                    pattern = re.compile(re.escape(entity_text))
                    for match in pattern.finditer(text):
                        entities.append({
                            'text': entity_text,
                            'original': entity_text,
                            'entity_id': entity_info.get('entity_id', ''),
                            'entity_type': entity_info.get('entity_type', '核心概念'),
                            'start': match.start(),
                            'end': match.end(),
                            'method': 'dictionary'
                        })
                except re.error:
                    pass  # 忽略编译错误
        
        # 策略3: 部分匹配（新增）- 识别包含实体关键词的短语
        for entity_text, entity_info in self.entity_dict.items():
            if len(entity_text) >= 3:  # 只处理长度>=3的实体，避免过多误匹配
                # 查找包含该实体的更长短语（前后可以有非空白字符）
                try:
                    # 匹配实体前后各0-5个字符
                    pattern = re.compile(r'.{0,5}' + re.escape(entity_text) + r'.{0,5}')
                    for match in pattern.finditer(text):
                        matched_text = match.group()
                        # 如果匹配的文本长度合理（不超过实体长度的2.5倍）
                        if len(matched_text) <= len(entity_text) * 2.5:
                            # 检查是否包含完整的实体
                            if entity_text in matched_text:
                                entities.append({
                                    'text': entity_text,  # 标准化为词典中的实体
                                    'original': matched_text,
                                    'entity_id': entity_info.get('entity_id', ''),
                                    'entity_type': entity_info.get('entity_type', '核心概念'),
                                    'start': match.start(),
                                    'end': match.end(),
                                    'method': 'partial'
                                })
                except re.error:
                    pass  # 忽略编译错误
        
        # 去重（保留最长的匹配）
        entities = self._deduplicate_entities(entities)
        
        return entities
    
    def _deduplicate_entities(self, entities):
        """去除重叠的实体，保留最长的"""
        if not entities:
            return []
        
        # 按长度降序排序
        entities.sort(key=lambda x: x['end'] - x['start'], reverse=True)
        
        result = []
        used_positions = set()
        
        for entity in entities:
            start, end = entity['start'], entity['end']
            # 检查是否与已有实体重叠
            overlap = False
            for pos in range(start, end):
                if pos in used_positions:
                    overlap = True
                    break
            
            if not overlap:
                result.append(entity)
                for pos in range(start, end):
                    used_positions.add(pos)
        
        return result


class CodeRecognizer:
    """代码识别器：识别代码片段和关联ID"""
    
    def __init__(self):
        self.code_entity_mapping = self._load_code_entity_mapping()
    
    def _load_code_entity_mapping(self):
        """加载代码-实体映射表"""
        mapping = {}
        mapping_path = os.path.join(BASE_DIR, 'data', 'code_entity_mapping.txt')
        if os.path.exists(mapping_path):
            with open(mapping_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = [p.strip() for p in line.split('|')]
                        if len(parts) >= 5:
                            code_id = parts[0].strip()
                            entity_name = parts[1].strip()
                            entity_type = parts[2].strip()
                            code_type = parts[3].strip()
                            description = parts[4].strip()
                            
                            mapping[code_id] = {
                                'entity_name': entity_name,
                                'entity_type': entity_type,
                                'code_type': code_type,
                                'description': description
                            }
        return mapping
    
    def recognize_code_snippets(self, text):
        """识别文本中的代码片段"""
        code_snippets = []
        
        # 模式1: 识别【关联ID：XXX】标记，并查找后续代码块
        association_pattern = re.compile(r'【关联ID[：:]\s*([^】]+)】', re.MULTILINE)
        for match in association_pattern.finditer(text):
            association_id = match.group(1).strip()
            
            # 查找关联ID后的代码块（向后查找500字符）
            id_end = match.end()
            search_end = min(len(text), id_end + 500)
            following_text = text[id_end:search_end]
            
            # 尝试查找后续的函数定义或代码块
            code_content = None
            code_start = id_end
            code_end = id_end
            
            # 查找函数定义
            func_match = re.search(
                r'(void|int|Status|bool|char|float|double|struct\s+\w+|\w+\*)\s+(\w+)\s*\([^)]*\)\s*\{',
                following_text,
                re.MULTILINE
            )
            
            if func_match:
                # 提取完整函数
                func_start_in_following = func_match.start()
                func_start_in_text = id_end + func_start_in_following
                brace_count = 1
                i = func_match.end() + id_end
                while i < len(text) and brace_count > 0:
                    if text[i] == '{':
                        brace_count += 1
                    elif text[i] == '}':
                        brace_count -= 1
                    i += 1
                if brace_count == 0:
                    code_end = i
                    code_content = text[func_start_in_text:code_end]
            else:
                # 查找代码块标记
                code_block_match = re.search(r'```(?:c|cpp|C)?\s*\n(.*?)```', following_text, re.DOTALL)
                if code_block_match:
                    code_start = id_end + code_block_match.start()
                    code_end = id_end + code_block_match.end()
                    code_content = code_block_match.group(0)
            
            # 从映射表中获取实体信息
            entity_info = self.code_entity_mapping.get(association_id, {})
            
            # 确保至少有文本内容
            text_content = match.group()
            if code_content:
                text_content = text_content + '\n' + code_content
            
            code_snippets.append({
                'type': 'association_id',
                'id': association_id,
                'code': code_content or '',  # 确保不为 None
                'start': match.start(),
                'end': code_end if code_content else match.end(),
                'text': text_content,
                'entity_name': entity_info.get('entity_name', ''),
                'entity_type': entity_info.get('entity_type', ''),
                'code_type': entity_info.get('code_type', 'association_id'),
                'description': entity_info.get('description', '')
            })
        
        # 模式2: 识别C语言函数定义 (void|int|Status|...)\s+\w+\s*\(
        function_pattern = re.compile(
            r'(?:^|\n)\s*(?:void|int|Status|bool|char|float|double|struct\s+\w+|\w+\*)\s+(\w+)\s*\([^)]*\)\s*\{',
            re.MULTILINE
        )
        for match in function_pattern.finditer(text):
            function_name = match.group(1)
            # 查找函数结束位置（匹配大括号）
            start_pos = match.end()
            brace_count = 1
            end_pos = start_pos
            i = start_pos
            while i < len(text) and brace_count > 0:
                if text[i] == '{':
                    brace_count += 1
                elif text[i] == '}':
                    brace_count -= 1
                i += 1
            if brace_count == 0:
                end_pos = i
            
            code_snippets.append({
                'type': 'function',
                'name': function_name,
                'code': text[match.start():end_pos],
                'start': match.start(),
                'end': end_pos,
                'text': text[match.start():end_pos]
            })
        
        # 模式3: 识别代码块（```c ... ```或缩进的代码块）
        code_block_pattern = re.compile(r'```(?:c|cpp|C)?\s*\n(.*?)```', re.DOTALL)
        for match in code_block_pattern.finditer(text):
            code_snippets.append({
                'type': 'code_block',
                'code': match.group(1),
                'start': match.start(),
                'end': match.end(),
                'text': match.group(0)
            })
        
        # 模式4: 识别算法描述后的代码（【算法描述】后的代码块）
        algo_desc_pattern = re.compile(r'【算法描述】\s*\n(.*?)(?=\n【|$)', re.DOTALL)
        for match in algo_desc_pattern.finditer(text):
            code_text = match.group(1).strip()
            # 检查是否包含函数定义或代码结构
            if re.search(r'(void|int|Status|\w+)\s+\w+\s*\(|typedef|struct|#define', code_text):
                code_snippets.append({
                    'type': 'algorithm_code',
                    'code': code_text,
                    'start': match.start(),
                    'end': match.end(),
                    'text': code_text
                })
        
        # 模式5: 识别/* 对应Algo-XXX的... */或// 对应 Algo-XXX：...注释，并提取后续的完整函数代码
        # 支持多种注释格式：
        # - /* 对应Algo-XXX的... */
        # - // 对应 Algo-XXX：...
        # - // 对应 Algo-XXX：...（行内注释）
        algo_comment_pattern = re.compile(
            r'(?:/\*\s*对应|//\s*对应)\s*(Algo-[^\s\*：:]+)[^\*：:\n]*(?:：|:)?[^\*】\n]*',
            re.MULTILINE
        )
        for match in algo_comment_pattern.finditer(text):
            algo_id = match.group(1).strip()
            # 查找注释后的代码（向前查找函数定义）
            comment_start = match.start()
            comment_end = match.end()
            
            # 向前查找函数定义开始位置（最多向前500字符）
            search_start = max(0, comment_start - 500)
            search_text = text[search_start:comment_end + 500]
            
            # 查找函数定义
            func_pattern = re.compile(
                r'(void|int|Status|bool|char|float|double|struct\s+\w+|\w+\*)\s+(\w+)\s*\([^)]*\)\s*\{',
                re.MULTILINE
            )
            func_match = func_pattern.search(search_text)
            
            if func_match:
                # 计算函数在原文中的位置
                func_start_in_search = func_match.start()
                func_start_in_text = search_start + func_start_in_search
                function_name = func_match.group(2)
                
                # 提取完整的函数代码（匹配大括号）
                code_start = func_start_in_text
                brace_count = 1
                i = func_match.end() + search_start
                while i < len(text) and brace_count > 0:
                    if text[i] == '{':
                        brace_count += 1
                    elif text[i] == '}':
                        brace_count -= 1
                    i += 1
                
                if brace_count == 0:
                    code_end = i
                    code_content = text[code_start:code_end]
                    
                    # 从映射表中获取实体信息
                    entity_info = self.code_entity_mapping.get(algo_id, {})
                    
                    code_snippets.append({
                        'type': 'algo_implementation',
                        'algo_id': algo_id,
                        'id': algo_id,  # 统一使用id字段
                        'function_name': function_name,
                        'code': code_content,
                        'start': code_start,
                        'end': code_end,
                        'text': code_content,
                        'entity_name': entity_info.get('entity_name', ''),
                        'entity_type': entity_info.get('entity_type', ''),
                        'code_type': entity_info.get('code_type', 'algo_implementation'),
                        'description': entity_info.get('description', '')
                    })
        
        return code_snippets
    
    def link_code_to_entities(self, code_snippets, entities, text):
        """将代码片段关联到实体"""
        code_entity_links = []
        
        for code_snippet in code_snippets:
            code_start = code_snippet['start']
            code_end = code_snippet['end']
            
            # 查找代码附近的实体
            # 扩大搜索范围：代码前后各200字符
            search_start = max(0, code_start - 200)
            search_end = min(len(text), code_end + 200)
            context = text[search_start:search_end]
            
            # 在上下文中查找实体
            linked_entities = []
            for entity in entities:
                entity_start = entity['start']
                entity_end = entity['end']
                
                # 如果实体在代码附近（前后500字符内）
                if (entity_start >= code_start - 500 and entity_start <= code_end + 500) or \
                   (entity_end >= code_start - 500 and entity_end <= code_end + 500):
                    linked_entities.append(entity)
            
            # 如果代码片段有关联ID，优先使用映射表关联
            association_id = code_snippet.get('id') or code_snippet.get('algo_id')
            if association_id:
                # 从映射表中查找对应的实体名称
                mapping_info = self.code_entity_mapping.get(association_id)
                if mapping_info:
                    entity_name = mapping_info.get('entity_name', '')
                    # 直接查找匹配的实体
                    for entity in entities:
                        if entity['text'] == entity_name or entity_name in entity['text']:
                            if entity not in linked_entities:
                                linked_entities.append(entity)
                
                # 如果映射表中没有，尝试从关联ID中提取算法名称
                if not mapping_info:
                    algo_name = association_id.replace('Algo-', '').replace('Algo_', '').split('-')[0]
                    
                    # 查找匹配的实体
                    for entity in entities:
                        entity_text = entity['text']
                        # 检查实体文本是否包含算法名称
                        if algo_name.lower() in entity_text.lower() or \
                           entity_text.lower() in algo_name.lower():
                            if entity not in linked_entities:
                                linked_entities.append(entity)
            
            # 如果代码片段有预定义的实体名称，直接关联
            if code_snippet.get('entity_name'):
                entity_name = code_snippet['entity_name']
                for entity in entities:
                    if entity['text'] == entity_name or entity_name in entity['text']:
                        if entity not in linked_entities:
                            linked_entities.append(entity)
            
            # 如果代码片段有函数名，尝试关联
            if code_snippet.get('function_name'):
                func_name = code_snippet['function_name']
                # 查找匹配的实体（函数名可能对应算法名）
                for entity in entities:
                    entity_text = entity['text']
                    # 检查函数名是否匹配实体（如QuickSort函数 -> 快速排序实体）
                    if func_name.lower() in entity_text.lower() or \
                       entity_text.lower() in func_name.lower() or \
                       self._is_function_related_to_entity(func_name, entity_text):
                        if entity not in linked_entities:
                            linked_entities.append(entity)
            
            # 去重
            seen_entities = set()
            unique_linked_entities = []
            for entity in linked_entities:
                entity_key = entity['text']
                if entity_key not in seen_entities:
                    seen_entities.add(entity_key)
                    unique_linked_entities.append(entity)
            
            if unique_linked_entities:
                code_entity_links.append({
                    'code_snippet': code_snippet,
                    'entities': unique_linked_entities
                })
        
        return code_entity_links
    
    def _is_function_related_to_entity(self, func_name, entity_text):
        """判断函数名是否与实体相关"""
        # 函数名到算法名的映射
        func_to_algo = {
            'QuickSort': ['快速排序', 'Quick Sort'],
            'Partition': ['划分', '一趟快速排序'],
            'QSort': ['快速排序', 'Quick Sort'],
            'HeapSort': ['堆排序', 'Heap Sort'],
            'HeapAdjust': ['筛选法', '调整堆', '堆调整'],
            'CreatHeap': ['建初堆', '建堆'],
            'MergeSort': ['归并排序', 'Merge Sort'],
            'Merge': ['归并', '合并'],
            'MSort': ['归并排序', 'Merge Sort'],
            'RadixSort': ['基数排序', 'Radix Sort'],
            'Distribute': ['分配'],
            'Collect': ['收集'],
            'SelectSort': ['简单选择排序', 'Simple Selection Sort'],
            'InsertSort': ['直接插入排序', 'Straight Insertion Sort'],
            'BInsertSort': ['折半插入排序', 'Binary Insertion Sort'],
            'ShellSort': ['希尔排序', 'Shell Sort'],
            'ShellInsert': ['希尔插入'],
            'BubbleSort': ['冒泡排序', 'Bubble Sort'],
            'SearchBST': ['二叉排序树查找', 'BST查找'],
            'InsertBST': ['二叉排序树插入', 'BST插入'],
            'DeleteBST': ['二叉排序树删除', 'BST删除'],
            'Search_Seq': ['顺序查找', 'Sequential Search'],
            'Search_Bin': ['折半查找', 'Binary Search'],
            'SearchHash': ['散列表查找', 'Hash Search']
        }
        
        # 检查函数名是否在映射中
        if func_name in func_to_algo:
            for algo_name in func_to_algo[func_name]:
                if algo_name.lower() in entity_text.lower():
                    return True
        
        return False


class RelationExtractor:
    """关系抽取器"""
    
    def __init__(self):
        self.patterns = self._load_relation_patterns()
        self.entity_recognizer = None  # 将在外部设置
    
    def _load_relation_patterns(self):
        """加载关系抽取模式"""
        patterns = []
        patterns_path = os.path.join(BASE_DIR, 'data', 'relation_patterns.txt')
        if os.path.exists(patterns_path):
            with open(patterns_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # 使用split('|', 2)只分割前两个|，第三个|之后的所有内容作为模式字符串
                        parts = [p.strip() for p in line.split('|', 2)]
                        if len(parts) >= 3:
                            rel_key = parts[0].strip()
                            rel_name = parts[1].strip()
                            pattern_str = parts[2].strip()
                            try:
                                patterns.append({
                                    'key': rel_key,
                                    'name': rel_name,
                                    'pattern': re.compile(pattern_str)
                                })
                            except re.error as e:
                                print(f'[WARN] 关系模式编译失败 {rel_key} (第{line_num}行): {pattern_str[:50] if len(pattern_str) > 50 else pattern_str}... 错误: {e}')
        return patterns
    
    def set_entity_recognizer(self, recognizer):
        """设置实体识别器，用于基于实体共现的关系抽取"""
        self.entity_recognizer = recognizer
    
    def extract(self, text, entities):
        """从文本中抽取关系（多策略融合）"""
        triples = []
        
        # 策略1: 基于模式匹配（原有方法）
        for rel_info in self.patterns:
            pattern = rel_info['pattern']
            for match in pattern.finditer(text):
                groups = match.groups()
                if len(groups) >= 2:
                    subject = groups[0].strip()
                    object_ = groups[1].strip()
                    
                    # 验证实体是否在识别的实体列表中
                    subject_entity = self._find_entity(subject, entities)
                    object_entity = self._find_entity(object_, entities)
                    
                    if subject_entity and object_entity:
                        triples.append({
                            'subject': subject_entity['text'],
                            'subject_type': subject_entity['entity_type'],
                            'predicate': rel_info['key'],
                            'predicate_name': rel_info['name'],
                            'object': object_entity['text'],
                            'object_type': object_entity['entity_type'],
                            'source_text': match.group(),
                            'method': 'pattern'
                        })
        
        # 策略2: 基于实体共现（新增）- 在同一句子中的实体可能相关
        sentences = re.split(r'[。！？；\n]', text)
        sentence_start = 0
        for sentence in sentences:
            if not sentence.strip():
                sentence_start += len(sentence) + 1
                continue
            
            # 计算句子在原文中的位置
            sentence_pos = text.find(sentence, sentence_start)
            if sentence_pos == -1:
                sentence_pos = sentence_start
            
            sentence_end = sentence_pos + len(sentence)
            sentence_entities = [e for e in entities 
                               if e['start'] >= sentence_pos and 
                                  e['end'] <= sentence_end]
            
            # 如果句子中有2个或更多实体，尝试建立关系
            if len(sentence_entities) >= 2:
                for i in range(len(sentence_entities)):
                    for j in range(i + 1, len(sentence_entities)):
                        e1 = sentence_entities[i]
                        e2 = sentence_entities[j]
                        
                        # 推断关系类型
                        relation = self._infer_relation(e1, e2, sentence)
                        if relation:
                            triples.append({
                                'subject': e1['text'],
                                'subject_type': e1['entity_type'],
                                'predicate': relation['key'],
                                'predicate_name': relation['name'],
                                'object': e2['text'],
                                'object_type': e2['entity_type'],
                                'source_text': sentence[:100],  # 限制长度
                                'method': 'cooccurrence'
                            })
            
            sentence_start = sentence_end + 1
        
        # 策略3: 基于定义模式（新增）- 识别"X是Y"、"X称为Y"等
        definition_patterns = [
            (r'(.+?)(是|称为|叫做|定义为|指)(.+?)[，。；\s]', 'is-a'),
            (r'(.+?)(包括|包含|有)(.+?)[，。；\s]', 'contains'),
            (r'(.+?)(用于|用来|应用于)(.+?)[，。；\s]', 'applied-in'),
            (r'(.+?)(基于|建立在|依赖于)(.+?)[，。；\s]', 'based-on'),
            (r'(.+?)(使用|利用|采用)(.+?)[，。；\s]', 'uses'),
            (r'(.+?)(实现于|通过.*?实现|用.*?实现)(.+?)[，。；\s]', 'implemented-by'),
        ]
        
        for pattern_str, rel_key in definition_patterns:
            try:
                pattern = re.compile(pattern_str)
                for match in pattern.finditer(text):
                    groups = match.groups()
                    if len(groups) >= 3:
                        subject = groups[0].strip()
                        object_ = groups[2].strip()
                        
                        # 只处理长度合理的实体
                        if len(subject) > 1 and len(object_) > 1 and len(subject) < 50 and len(object_) < 50:
                            subject_entity = self._find_entity(subject, entities)
                            object_entity = self._find_entity(object_, entities)
                            
                            if subject_entity and object_entity:
                                triples.append({
                                    'subject': subject_entity['text'],
                                    'subject_type': subject_entity['entity_type'],
                                    'predicate': rel_key,
                                    'predicate_name': self._get_relation_name(rel_key),
                                    'object': object_entity['text'],
                                    'object_type': object_entity['entity_type'],
                                    'source_text': match.group()[:100],
                                    'method': 'definition'
                                })
            except re.error:
                pass  # 忽略编译错误
        
        # 去重
        triples = self._deduplicate_triples(triples)
        
        return triples
    
    def _infer_relation(self, e1, e2, sentence):
        """根据实体类型和上下文推断关系"""
        # 简单的启发式规则
        type1 = e1['entity_type']
        type2 = e2['entity_type']
        
        # 如果一个是算法，一个是数据结构，可能是"使用"关系
        if '算法' in type1 and '结构' in type2:
            return {'key': 'uses', 'name': '使用'}
        elif '结构' in type1 and '算法' in type2:
            return {'key': 'uses', 'name': '使用'}
        
        # 如果一个是具体实现，一个是抽象概念，可能是"实现于"关系
        if '存储结构' in type1 and ('线性结构' in type2 or '树形结构' in type2 or '图形结构' in type2):
            return {'key': 'implemented-by', 'name': '实现于'}
        elif ('线性结构' in type1 or '树形结构' in type1 or '图形结构' in type1) and '存储结构' in type2:
            return {'key': 'implemented-by', 'name': '实现于'}
        
        # 如果一个是具体类型，一个是分类，可能是"属于"关系
        if '结构' in type1 and '结构分类' in type2:
            return {'key': 'is-a', 'name': '属于'}
        elif '结构分类' in type1 and '结构' in type2:
            return {'key': 'contains', 'name': '包含'}
        
        # 检查句子中的关键词
        if any(word in sentence for word in ['使用', '利用', '采用']):
            return {'key': 'uses', 'name': '使用'}
        elif any(word in sentence for word in ['基于', '建立在', '依赖于']):
            return {'key': 'based-on', 'name': '基于'}
        elif any(word in sentence for word in ['是', '属于', '一种']):
            return {'key': 'is-a', 'name': '属于'}
        
        # 默认返回"相关"关系（但只在实体类型不同时）
        if type1 != type2:
            return {'key': 'related-to', 'name': '相关'}
        
        return None  # 如果无法推断，返回None
    
    def _get_relation_name(self, rel_key):
        """获取关系的中文名称"""
        for rel_info in self.patterns:
            if rel_info['key'] == rel_key:
                return rel_info['name']
        return rel_key
    
    def _deduplicate_triples(self, triples):
        """去除重复的三元组"""
        seen = set()
        result = []
        for triple in triples:
            key = (triple['subject'], triple['predicate'], triple['object'])
            if key not in seen:
                seen.add(key)
                result.append(triple)
        return result
    
    def _find_entity(self, text, entities):
        """在实体列表中查找匹配的实体"""
        for entity in entities:
            if entity['text'] in text or text in entity['text']:
                return entity
        return None


class Neo4jStorage:
    """Neo4j图数据库存储"""
    
    def __init__(self, uri="bolt://localhost:7687", user="neo4j", password="password"):
        self.uri = uri
        self.user = user
        self.password = password
        self.driver = None
        
        if NEO4J_AVAILABLE:
            try:
                self.driver = GraphDatabase.driver(uri, auth=(user, password))
                # 测试连接
                with self.driver.session() as session:
                    session.run("RETURN 1")
                print(f'[OK] Neo4j连接成功: {uri}')
            except Exception as e:
                print(f'[ERROR] Neo4j连接失败: {e}')
                self.driver = None
    
    def close(self):
        """关闭连接"""
        if self.driver:
            self.driver.close()
    
    def create_entity(self, session, entity_text, entity_type, entity_id):
        """创建实体节点"""
        query = """
        MERGE (e:Entity {text: $text})
        SET e.type = $type,
            e.entity_id = $entity_id,
            e.updated_at = timestamp()
        RETURN e
        """
        session.run(query, text=entity_text, type=entity_type, entity_id=entity_id)
    
    def create_relation(self, session, subject, predicate, object_, subject_type=None, object_type=None):
        """创建关系"""
        # 先确保实体存在
        self.create_entity(session, subject, subject_type or 'Unknown', '')
        self.create_entity(session, object_, object_type or 'Unknown', '')
        
        # 创建关系
        rel_type = predicate.upper().replace('-', '_')
        query = f"""
        MATCH (s:Entity {{text: $subject}})
        MATCH (o:Entity {{text: $object}})
        MERGE (s)-[r:{rel_type}]->(o)
        SET r.updated_at = timestamp()
        RETURN r
        """
        try:
            session.run(query, subject=subject, object=object_)
        except Exception as e:
            # 如果关系类型包含特殊字符，使用通用关系
            query = """
            MATCH (s:Entity {text: $subject})
            MATCH (o:Entity {text: $object})
            MERGE (s)-[r:RELATED_TO {type: $predicate}]->(o)
            SET r.updated_at = timestamp()
            RETURN r
            """
            session.run(query, subject=subject, object=object_, predicate=predicate)
    
    def create_code_entity(self, session, code_id, code_type, code_content, function_name=None, algo_id=None):
        """创建代码实体"""
        # 处理 code_content 为 None 的情况
        if code_content is None:
            code_content = ''
        else:
            # 限制代码内容长度，避免过长
            code_content = code_content[:5000] if len(code_content) > 5000 else code_content
        
        query = """
        MERGE (c:Code {id: $code_id})
        SET c.type = $code_type,
            c.content = $code_content,
            c.function_name = $function_name,
            c.algo_id = $algo_id,
            c.updated_at = timestamp()
        RETURN c
        """
        session.run(query, 
                   code_id=code_id,
                   code_type=code_type,
                   code_content=code_content,
                   function_name=function_name,
                   algo_id=algo_id)
    
    def link_code_to_entity(self, session, code_id, entity_text, relation_type='IMPLEMENTED_BY'):
        """关联代码到实体"""
        query = """
        MATCH (c:Code {id: $code_id})
        MATCH (e:Entity {text: $entity_text})
        MERGE (e)-[r:IMPLEMENTED_BY]->(c)
        SET r.type = $relation_type,
            r.updated_at = timestamp()
        RETURN r
        """
        try:
            session.run(query, code_id=code_id, entity_text=entity_text, relation_type=relation_type)
        except Exception as e:
            # 使用通用关系
            query = """
            MATCH (c:Code {id: $code_id})
            MATCH (e:Entity {text: $entity_text})
            MERGE (e)-[r:RELATED_TO]->(c)
            SET r.type = $relation_type,
                r.updated_at = timestamp()
            RETURN r
            """
            session.run(query, code_id=code_id, entity_text=entity_text, relation_type=relation_type)
    
    def batch_store(self, entities, triples):
        """批量存储实体和关系"""
        if not self.driver:
            print('[WARN] Neo4j未连接，跳过存储')
            return
        
        with self.driver.session() as session:
            # 存储实体
            for entity in entities:
                self.create_entity(
                    session,
                    entity['text'],
                    entity['entity_type'],
                    entity.get('entity_id', '')
                )
            
            # 存储关系
            for triple in triples:
                self.create_relation(
                    session,
                    triple['subject'],
                    triple['predicate'],
                    triple['object'],
                    triple.get('subject_type'),
                    triple.get('object_type')
                )
        
        print(f'[OK] 已存储 {len(entities)} 个实体和 {len(triples)} 条关系到Neo4j')


def process_text_file(file_path, processor, entity_recognizer, relation_extractor, code_recognizer=None):
    """处理单个文本文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # 分词
    segments = processor.segment_mixed(text)
    
    # 实体识别（多策略）
    entities = entity_recognizer.recognize(text)
    
    # 设置实体识别器到关系抽取器（用于共现分析）
    relation_extractor.set_entity_recognizer(entity_recognizer)
    
    # 关系抽取（多策略）
    triples = relation_extractor.extract(text, entities)
    
    # 代码识别和关联（新增）
    code_snippets = []
    code_entity_links = []
    if code_recognizer:
        code_snippets = code_recognizer.recognize_code_snippets(text)
        code_entity_links = code_recognizer.link_code_to_entities(code_snippets, entities, text)
    
    return {
        'file': os.path.basename(file_path),
        'segments': segments,
        'entities': entities,
        'triples': triples,
        'code_snippets': code_snippets,
        'code_entity_links': code_entity_links
    }


def batch_process(neo4j_uri=None, neo4j_user="neo4j", neo4j_password="password"):
    """批量处理所有文本文件"""
    print('[INFO] 开始批量处理文本文件...')
    
    # 初始化组件
    processor = TextProcessor()
    entity_recognizer = EntityRecognizer()
    relation_extractor = RelationExtractor()
    code_recognizer = CodeRecognizer()  # 新增：代码识别器
    
    # 初始化Neo4j（如果提供）
    neo4j_storage = None
    if neo4j_uri and NEO4J_AVAILABLE:
        neo4j_storage = Neo4jStorage(neo4j_uri, neo4j_user, neo4j_password)
    
    all_results = []
    all_entities = []
    all_triples = []
    
    # 处理所有txt文件
    txt_files = [f for f in os.listdir(TXT_DIR) if f.endswith('.txt')]
    total = len(txt_files)
    
    all_code_snippets = []
    all_code_links = []
    
    for idx, txt_file in enumerate(sorted(txt_files), 1):
        txt_path = os.path.join(TXT_DIR, txt_file)
        try:
            result = process_text_file(txt_path, processor, entity_recognizer, relation_extractor, code_recognizer)
            all_results.append(result)
            all_entities.extend(result['entities'])
            all_triples.extend(result['triples'])
            all_code_snippets.extend(result.get('code_snippets', []))
            all_code_links.extend(result.get('code_entity_links', []))
            
            if (idx % 10 == 0) or (idx == total):
                code_count = len(result.get('code_snippets', []))
                print(f'[进度] {idx}/{total} 已完成 - 实体: {len(result["entities"])}, 关系: {len(result["triples"])}, 代码: {code_count}')
        except Exception as e:
            print(f'[ERROR] 处理 {txt_file} 时出错: {e}')
    
    # 去重实体和关系
    unique_entities = {}
    for entity in all_entities:
        key = entity['text']
        if key not in unique_entities:
            unique_entities[key] = entity
    
    unique_triples = []
    seen = set()
    for triple in all_triples:
        key = (triple['subject'], triple['predicate'], triple['object'])
        if key not in seen:
            seen.add(key)
            unique_triples.append(triple)
    
    # 去重代码片段（基于关联ID或函数名）
    unique_code_snippets = {}
    for code_snippet in all_code_snippets:
        # 使用关联ID或函数名作为唯一标识
        code_id = code_snippet.get('algo_id') or \
                  code_snippet.get('id') or \
                  code_snippet.get('function_name') or \
                  f"code_{code_snippet['start']}_{code_snippet['end']}"
        
        if code_id not in unique_code_snippets:
            unique_code_snippets[code_id] = code_snippet
    
    # 保存JSON
    output_data = {
        'entities': list(unique_entities.values()),
        'triples': unique_triples,
        'code_snippets': list(unique_code_snippets.values()),
        'code_entity_links': all_code_links,
        'statistics': {
            'total_files': total,
            'total_entities': len(unique_entities),
            'total_triples': len(unique_triples),
            'total_code_snippets': len(unique_code_snippets),
            'total_code_links': len(all_code_links),
            'entities_by_type': {}
        }
    }
    
    # 统计实体类型
    for entity in unique_entities.values():
        entity_type = entity['entity_type']
        output_data['statistics']['entities_by_type'][entity_type] = \
            output_data['statistics']['entities_by_type'].get(entity_type, 0) + 1
    
    json_path = os.path.join(JSON_DIR, 'kg_advanced.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print(f'\n[统计]')
    print(f'  处理文件数: {total}')
    print(f'  识别实体数: {len(unique_entities)}')
    print(f'  抽取关系数: {len(unique_triples)}')
    print(f'  识别代码片段数: {len(unique_code_snippets)}')
    print(f'  代码-实体关联数: {len(all_code_links)}')
    print(f'  已保存到: {json_path}')
    
    # 按方法统计实体识别
    entity_methods = {}
    for entity in unique_entities.values():
        method = entity.get('method', 'unknown')
        entity_methods[method] = entity_methods.get(method, 0) + 1
    
    # 按方法统计关系抽取
    triple_methods = {}
    for triple in unique_triples:
        method = triple.get('method', 'unknown')
        triple_methods[method] = triple_methods.get(method, 0) + 1
    
    # 按实体类型统计
    entities_by_type = {}
    for entity in unique_entities.values():
        entity_type = entity['entity_type']
        entities_by_type[entity_type] = entities_by_type.get(entity_type, 0) + 1
    
    # 按关系类型统计
    relations_by_type = {}
    for triple in unique_triples:
        rel_type = triple['predicate']
        relations_by_type[rel_type] = relations_by_type.get(rel_type, 0) + 1
    
    print(f'\n[实体识别方法统计]')
    for method, count in sorted(entity_methods.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(unique_entities) * 100 if unique_entities else 0
        print(f'  {method}: {count} ({percentage:.1f}%)')
    
    print(f'\n[关系抽取方法统计]')
    for method, count in sorted(triple_methods.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(unique_triples) * 100 if unique_triples else 0
        print(f'  {method}: {count} ({percentage:.1f}%)')
    
    print(f'\n[实体类型分布（Top 10）]')
    for entity_type, count in sorted(entities_by_type.items(), key=lambda x: x[1], reverse=True)[:10]:
        percentage = count / len(unique_entities) * 100 if unique_entities else 0
        print(f'  {entity_type}: {count} ({percentage:.1f}%)')
    
    print(f'\n[关系类型分布（Top 10）]')
    for rel_type, count in sorted(relations_by_type.items(), key=lambda x: x[1], reverse=True)[:10]:
        percentage = count / len(unique_triples) * 100 if unique_triples else 0
        print(f'  {rel_type}: {count} ({percentage:.1f}%)')
    
    # 统计代码片段类型
    code_by_type = {}
    for code_snippet in unique_code_snippets.values():
        code_type = code_snippet.get('type', 'unknown')
        code_by_type[code_type] = code_by_type.get(code_type, 0) + 1
    
    print(f'\n[代码片段类型分布]')
    for code_type, count in sorted(code_by_type.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(unique_code_snippets) * 100 if unique_code_snippets else 0
        print(f'  {code_type}: {count} ({percentage:.1f}%)')
    
    # 更新输出数据中的统计信息
    output_data['statistics']['entities_by_type'] = entities_by_type
    output_data['statistics']['relations_by_type'] = relations_by_type
    output_data['statistics']['entity_methods'] = entity_methods
    output_data['statistics']['triple_methods'] = triple_methods
    output_data['statistics']['code_by_type'] = code_by_type
    
    # 存储到Neo4j
    if neo4j_storage and neo4j_storage.driver:
        neo4j_storage.batch_store(list(unique_entities.values()), unique_triples)
        
        # 存储代码片段和关联（新增）
        with neo4j_storage.driver.session() as session:
            for code_snippet in unique_code_snippets.values():
                code_id = code_snippet.get('algo_id') or \
                         code_snippet.get('id') or \
                         code_snippet.get('function_name') or \
                         f"code_{code_snippet['start']}_{code_snippet['end']}"
                
                # 获取代码内容，优先使用 code 字段，其次使用 text 字段，最后使用空字符串
                code_content = code_snippet.get('code') or code_snippet.get('text') or ''
                
                neo4j_storage.create_code_entity(
                    session,
                    code_id=code_id,
                    code_type=code_snippet.get('type', 'unknown'),
                    code_content=code_content,
                    function_name=code_snippet.get('function_name'),
                    algo_id=code_snippet.get('algo_id') or code_snippet.get('id')
                )
            
            # 创建代码-实体关联
            for link in all_code_links:
                code_snippet = link['code_snippet']
                code_id = code_snippet.get('algo_id') or \
                         code_snippet.get('id') or \
                         code_snippet.get('function_name') or \
                         f"code_{code_snippet['start']}_{code_snippet['end']}"
                
                for entity in link['entities']:
                    neo4j_storage.link_code_to_entity(
                        session,
                        code_id=code_id,
                        entity_text=entity['text'],
                        relation_type='IMPLEMENTED_BY'
                    )
        
        print(f'[OK] 已存储 {len(unique_code_snippets)} 个代码片段和 {len(all_code_links)} 个代码-实体关联到Neo4j')
        neo4j_storage.close()
    
    return output_data


if __name__ == '__main__':
    # 配置Neo4j连接（根据需要修改）
    NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
    NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', '12345678')
    
    # 批量处理
    batch_process(
        neo4j_uri=NEO4J_URI,
        neo4j_user=NEO4J_USER,
        neo4j_password=NEO4J_PASSWORD
    )

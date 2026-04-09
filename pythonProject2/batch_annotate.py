"""
智能批量标注脚本
支持自动提取实体和关系，可扩展接入大模型API
"""
import json
import re
import os
from typing import List, Dict, Tuple

class AutoAnnotator:
    """自动标注器"""
    
    def __init__(self):
        self.entity_id_counter = 0
        self.entities = []
        self.relations = []
        
        # 实体模式（基于关键词和上下文）
        self.entity_patterns = {
            '数据结构': ['栈', '队列', '树', '图', '线性表', '数组', '链表', '二叉树', '哈希表', '堆'],
            '算法': ['排序', '查找', '遍历', '插入', '删除', '搜索', '匹配'],
            '复杂度': ['时间复杂度', '空间复杂度', 'O(n)', 'O(logn)', 'O(n²)', 'O(1)'],
            '存储结构': ['顺序存储', '链式存储', '索引存储', '散列存储'],
            '操作': ['插入', '删除', '查找', '遍历', '排序', '合并', '分裂'],
        }
        
        # 关系模式（基于语言模式）
        self.relation_patterns = [
            (r'(.+?)是(.+?)的一种', 'is-a'),
            (r'(.+?)属于(.+?)', 'is-a'),
            (r'(.+?)包含(.+?)', 'contains'),
            (r'(.+?)由(.+?)组成', 'contains'),
            (r'(.+?)使用(.+?)', 'uses'),
            (r'(.+?)采用(.+?)', 'uses'),
            (r'(.+?)基于(.+?)', 'based-on'),
            (r'(.+?)依赖(.+?)', 'depends-on'),
            (r'(.+?)实现(.+?)', 'used-in'),
            (r'(.+?)优化(.+?)', 'optimizes'),
            (r'(.+?)改进(.+?)', 'improves'),
        ]
    
    def extract_entities_from_text(self, text: str, file_name: str) -> List[Dict]:
        """从文本中提取实体"""
        entities = []
        
        # 基于关键词提取
        for entity_type, keywords in self.entity_patterns.items():
            for keyword in keywords:
                if keyword in text:
                    entity_id = f"E{self.entity_id_counter:03d}"
                    self.entity_id_counter += 1
                    entities.append({
                        'id': entity_id,
                        'name': keyword,
                        'type': entity_type,
                        'file': file_name
                    })
        
        return entities
    
    def extract_relations_from_text(self, text: str) -> List[Dict]:
        """从文本中提取关系"""
        relations = []
        
        for pattern, relation_type in self.relation_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                if len(match.groups()) >= 2:
                    subject = match.group(1).strip()
                    obj = match.group(2).strip()
                    relations.append({
                        'subject': subject,
                        'predicate': relation_type,
                        'object': obj
                    })
        
        return relations
    
    def annotate_file(self, file_path: str, file_name: str) -> Tuple[List[Dict], List[Dict]]:
        """标注单个文件"""
        print(f"  正在标注: {file_name}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            entities = self.extract_entities_from_text(text, file_name)
            relations = self.extract_relations_from_text(text)
            
            print(f"    - 提取实体: {len(entities)}个")
            print(f"    - 提取关系: {len(relations)}个")
            
            return entities, relations
        except Exception as e:
            print(f"    ✗ 错误: {e}")
            return [], []
    
    def batch_annotate(self, file_list: List[str], base_dir: str) -> Dict:
        """批量标注多个文件"""
        print("=" * 60)
        print("开始批量标注")
        print("=" * 60)
        
        all_entities = []
        all_relations = []
        files_info = {}
        
        for idx, file_name in enumerate(file_list, 1):
            print(f"\n[{idx}/{len(file_list)}] 处理文件: {file_name}")
            
            file_path = os.path.join(base_dir, file_name)
            if not os.path.exists(file_path):
                print(f"  ✗ 文件不存在，跳过")
                continue
            
            entities, relations = self.annotate_file(file_path, file_name)
            all_entities.extend(entities)
            all_relations.extend(relations)
            
            # 记录文件信息
            files_info[file_name] = {
                'page_range': self._extract_page_range(file_name),
                'description': f'自动标注 - {file_name}',
                'entity_count': len(entities),
                'relation_count': len(relations)
            }
        
        return {
            'entities': all_entities,
            'relations': all_relations,
            'files': files_info
        }
    
    def _extract_page_range(self, file_name: str) -> str:
        """从文件名提取页码范围"""
        match = re.search(r'page_(\d+)_(\d+)', file_name)
        if match:
            return f"{int(match.group(1))}-{int(match.group(2))}"
        return "unknown"


class LLMAnnotator(AutoAnnotator):
    """
    大模型标注器（扩展接口）
    可以接入OpenAI、Claude、ChatGLM等大模型API
    """
    
    def __init__(self, api_key: str = None, model: str = "gpt-4"):
        super().__init__()
        self.api_key = api_key
        self.model = model
    
    def annotate_with_llm(self, text: str, file_name: str) -> Tuple[List[Dict], List[Dict]]:
        """
        使用大模型进行标注
        TODO: 实现API调用
        """
        # 这里可以接入大模型API
        # 示例提示词：
        prompt = f"""
请对以下数据结构教材内容进行知识图谱标注：

文本内容：
{text[:500]}...

请提取：
1. 实体（概念、算法、数据结构等）
2. 实体之间的关系（is-a, contains, uses等）

返回JSON格式。
"""
        
        # TODO: 调用API
        # response = openai.ChatCompletion.create(...)
        
        # 暂时使用基础方法
        return super().annotate_file(file_name, file_name)


def main():
    """主函数"""
    print("智能批量标注工具")
    print("=" * 60)
    
    # 配置
    base_dir = "output/txt"
    output_file = "output/txt/annotations.json"
    
    # 读取现有标注
    if os.path.exists(output_file):
        with open(output_file, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
        print(f"✓ 已加载现有标注")
        print(f"  - 现有实体: {len(existing_data.get('entities', []))}个")
        print(f"  - 现有关系: {len(existing_data.get('relations', []))}个")
    else:
        existing_data = {
            'version': '5.0',
            'description': '批量自动标注数据',
            'files': {},
            'entities': [],
            'relations': []
        }
    
    # 选择要标注的文件（第4-10个文件）
    files_to_annotate = [
        'page_016_020.txt',
        'page_021_025.txt',
        'page_026_030.txt',
        'page_031_035.txt',
        'page_036_040.txt',
        'page_041_045.txt',
        'page_046_050.txt',
    ]
    
    print(f"\n准备标注 {len(files_to_annotate)} 个文件")
    
    # 创建标注器
    annotator = AutoAnnotator()
    annotator.entity_id_counter = len(existing_data['entities'])
    
    # 批量标注
    result = annotator.batch_annotate(files_to_annotate, base_dir)
    
    # 合并结果
    existing_data['entities'].extend(result['entities'])
    existing_data['relations'].extend(result['relations'])
    existing_data['files'].update(result['files'])
    
    # 更新统计
    entity_types = {}
    relation_types = {}
    for entity in existing_data['entities']:
        entity_type = entity.get('type', 'unknown')
        entity_types[entity_type] = entity_types.get(entity_type, 0) + 1
    for relation in existing_data['relations']:
        rel_type = relation.get('predicate', 'unknown')
        relation_types[rel_type] = relation_types.get(rel_type, 0) + 1
    
    existing_data['statistics'] = {
        'total_entities': len(existing_data['entities']),
        'total_relations': len(existing_data['relations']),
        'total_files': len(existing_data['files']),
        'entity_types': entity_types,
        'relation_types': relation_types
    }
    
    # 保存
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 60)
    print("批量标注完成！")
    print("=" * 60)
    print(f"总实体数: {existing_data['statistics']['total_entities']}")
    print(f"总关系数: {existing_data['statistics']['total_relations']}")
    print(f"已标注文件: {existing_data['statistics']['total_files']}个")
    print(f"\n已保存到: {output_file}")
    
    # 显示进度
    total_files = 60
    annotated_files = existing_data['statistics']['total_files']
    progress = (annotated_files / total_files) * 100
    print(f"\n标注进度: {annotated_files}/{total_files} ({progress:.1f}%)")


if __name__ == '__main__':
    main()

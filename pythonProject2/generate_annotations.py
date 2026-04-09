"""
为output/txt目录前10页生成详细标注
"""
import json

# 定义标注数据
annotations = {
    "version": "4.0",
    "description": "训练集标注数据 - output/txt目录前10页详细标注",
    "files": {
        "page_001_005.txt": {"page_range": "1-5", "description": "封面、前言、目录"},
        "page_006_010.txt": {"page_range": "6-10", "description": "第1章绪论：数据结构研究内容、基本概念"}
    },
    "entities": [],
    "relations": []
}

# 实体列表
entities = [
    # 第1章 - 基础概念
    {"id": "E001", "name": "数据结构", "type": "学科", "file": "page_006_010.txt"},
    {"id": "E002", "name": "非数值计算问题", "type": "问题类型", "file": "page_006_010.txt"},
    {"id": "E003", "name": "数值计算问题", "type": "问题类型", "file": "page_006_010.txt"},
    {"id": "E004", "name": "学生学籍管理系统", "type": "应用案例", "file": "page_006_010.txt"},
    {"id": "E005", "name": "线性表", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E006", "name": "人机对弈", "type": "应用案例", "file": "page_006_010.txt"},
    {"id": "E007", "name": "井字棋", "type": "应用案例", "file": "page_006_010.txt"},
    {"id": "E008", "name": "树", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E009", "name": "最短路径", "type": "算法问题", "file": "page_006_010.txt"},
    {"id": "E010", "name": "图", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E011", "name": "带权图", "type": "数据结构", "file": "page_006_010.txt"},
    
    # 数据相关概念
    {"id": "E012", "name": "数据", "type": "基本概念", "file": "page_006_010.txt"},
    {"id": "E013", "name": "数据元素", "type": "基本概念", "file": "page_006_010.txt"},
    {"id": "E014", "name": "数据项", "type": "基本概念", "file": "page_006_010.txt"},
    {"id": "E015", "name": "数据对象", "type": "基本概念", "file": "page_006_010.txt"},
    {"id": "E016", "name": "记录", "type": "基本概念", "file": "page_006_010.txt"},
    
    # 逻辑结构
    {"id": "E017", "name": "逻辑结构", "type": "结构类型", "file": "page_006_010.txt"},
    {"id": "E018", "name": "存储结构", "type": "结构类型", "file": "page_006_010.txt"},
    {"id": "E019", "name": "物理结构", "type": "结构类型", "file": "page_006_010.txt"},
    {"id": "E020", "name": "集合结构", "type": "逻辑结构", "file": "page_006_010.txt"},
    {"id": "E021", "name": "线性结构", "type": "逻辑结构", "file": "page_006_010.txt"},
    {"id": "E022", "name": "树结构", "type": "逻辑结构", "file": "page_006_010.txt"},
    {"id": "E023", "name": "图结构", "type": "逻辑结构", "file": "page_006_010.txt"},
    {"id": "E024", "name": "网状结构", "type": "逻辑结构", "file": "page_006_010.txt"},
    {"id": "E025", "name": "非线性结构", "type": "逻辑结构", "file": "page_006_010.txt"},
    
    # 存储结构
    {"id": "E026", "name": "顺序存储结构", "type": "存储结构", "file": "page_006_010.txt"},
    {"id": "E027", "name": "链式存储结构", "type": "存储结构", "file": "page_006_010.txt"},
    {"id": "E028", "name": "数组", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E029", "name": "指针", "type": "编程概念", "file": "page_006_010.txt"},
    
    # 线性结构的具体类型
    {"id": "E030", "name": "栈", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E031", "name": "队列", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E032", "name": "字符串", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E033", "name": "广义表", "type": "数据结构", "file": "page_006_010.txt"},
    
    # 树和图的具体类型
    {"id": "E034", "name": "二叉树", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E035", "name": "有向图", "type": "数据结构", "file": "page_006_010.txt"},
    {"id": "E036", "name": "无向图", "type": "数据结构", "file": "page_006_010.txt"},
    
    # 数据类型相关
    {"id": "E037", "name": "数据类型", "type": "基本概念", "file": "page_006_010.txt"},
    {"id": "E038", "name": "抽象数据类型", "type": "基本概念", "file": "page_006_010.txt"},
    {"id": "E039", "name": "ADT", "type": "基本概念", "file": "page_006_010.txt"},
    {"id": "E040", "name": "整型", "type": "数据类型", "file": "page_006_010.txt"},
    {"id": "E041", "name": "实型", "type": "数据类型", "file": "page_006_010.txt"},
    {"id": "E042", "name": "字符型", "type": "数据类型", "file": "page_006_010.txt"},
    
    # 语言和工具
    {"id": "E043", "name": "C语言", "type": "编程语言", "file": "page_006_010.txt"},
    {"id": "E044", "name": "C++", "type": "编程语言", "file": "page_006_010.txt"},
    {"id": "E045", "name": "类C语言", "type": "描述语言", "file": "page_006_010.txt"},
    {"id": "E046", "name": "伪码", "type": "描述语言", "file": "page_006_010.txt"},
    
    # 复数ADT示例
    {"id": "E047", "name": "复数", "type": "抽象数据类型", "file": "page_006_010.txt"},
    {"id": "E048", "name": "实部", "type": "数据项", "file": "page_006_010.txt"},
    {"id": "E049", "name": "虚部", "type": "数据项", "file": "page_006_010.txt"},
    
    # 语法元素
    {"id": "E050", "name": "预定义常量", "type": "语法元素", "file": "page_006_010.txt"},
    {"id": "E051", "name": "Status", "type": "数据类型", "file": "page_006_010.txt"},
    {"id": "E052", "name": "ElemType", "type": "数据类型", "file": "page_006_010.txt"},
    {"id": "E053", "name": "typedef", "type": "语法关键字", "file": "page_006_010.txt"},
    {"id": "E054", "name": "引用参数", "type": "语法概念", "file": "page_006_010.txt"},
    {"id": "E055", "name": "值参数", "type": "语法概念", "file": "page_006_010.txt"},
    {"id": "E056", "name": "new", "type": "操作符", "file": "page_006_010.txt"},
    {"id": "E057", "name": "delete", "type": "操作符", "file": "page_006_010.txt"},
    
    # 控制结构
    {"id": "E058", "name": "if语句", "type": "控制结构", "file": "page_006_010.txt"},
    {"id": "E059", "name": "switch语句", "type": "控制结构", "file": "page_006_010.txt"},
    {"id": "E060", "name": "for循环", "type": "控制结构", "file": "page_006_010.txt"},
    {"id": "E061", "name": "while循环", "type": "控制结构", "file": "page_006_010.txt"},
    {"id": "E062", "name": "do-while循环", "type": "控制结构", "file": "page_006_010.txt"},
    
    # 历史人物和著作
    {"id": "E063", "name": "D.E.Knuth", "type": "人物", "file": "page_006_010.txt"},
    {"id": "E064", "name": "Wirth", "type": "人物", "file": "page_006_010.txt"},
    {"id": "E065", "name": "计算机程序设计艺术", "type": "著作", "file": "page_006_010.txt"},
    {"id": "E066", "name": "算法+数据结构=程序", "type": "著作", "file": "page_006_010.txt"},
    
    # 相关学科
    {"id": "E067", "name": "操作系统", "type": "学科", "file": "page_006_010.txt"},
    {"id": "E068", "name": "编译原理", "type": "学科", "file": "page_006_010.txt"},
    {"id": "E069", "name": "信息检索", "type": "学科", "file": "page_006_010.txt"},
]

# 关系列表
relations = [
    # 数据结构研究内容
    {"subject": "数据结构", "predicate": "solves", "object": "非数值计算问题"},
    {"subject": "学生学籍管理系统", "predicate": "abstracts-to", "object": "线性表"},
    {"subject": "人机对弈", "predicate": "abstracts-to", "object": "树"},
    {"subject": "井字棋", "predicate": "abstracts-to", "object": "树"},
    {"subject": "最短路径", "predicate": "abstracts-to", "object": "图"},
    {"subject": "最短路径", "predicate": "uses", "object": "带权图"},
    
    # 基本概念层次关系
    {"subject": "数据元素", "predicate": "is-a", "object": "数据"},
    {"subject": "数据项", "predicate": "is-a", "object": "数据元素"},
    {"subject": "数据对象", "predicate": "contains", "object": "数据元素"},
    {"subject": "记录", "predicate": "synonym", "object": "数据元素"},
    
    # 数据结构的组成
    {"subject": "数据结构", "predicate": "contains", "object": "逻辑结构"},
    {"subject": "数据结构", "predicate": "contains", "object": "存储结构"},
    {"subject": "存储结构", "predicate": "synonym", "object": "物理结构"},
    
    # 逻辑结构分类
    {"subject": "集合结构", "predicate": "is-a", "object": "逻辑结构"},
    {"subject": "线性结构", "predicate": "is-a", "object": "逻辑结构"},
    {"subject": "树结构", "predicate": "is-a", "object": "逻辑结构"},
    {"subject": "图结构", "predicate": "is-a", "object": "逻辑结构"},
    {"subject": "网状结构", "predicate": "synonym", "object": "图结构"},
    {"subject": "树结构", "predicate": "is-a", "object": "非线性结构"},
    {"subject": "图结构", "predicate": "is-a", "object": "非线性结构"},
    {"subject": "集合结构", "predicate": "is-a", "object": "非线性结构"},
    
    # 存储结构分类
    {"subject": "顺序存储结构", "predicate": "is-a", "object": "存储结构"},
    {"subject": "链式存储结构", "predicate": "is-a", "object": "存储结构"},
    {"subject": "顺序存储结构", "predicate": "implemented-by", "object": "数组"},
    {"subject": "链式存储结构", "predicate": "uses", "object": "指针"},
    
    # 线性结构的具体类型
    {"subject": "线性表", "predicate": "is-a", "object": "线性结构"},
    {"subject": "栈", "predicate": "is-a", "object": "线性表"},
    {"subject": "队列", "predicate": "is-a", "object": "线性表"},
    {"subject": "字符串", "predicate": "is-a", "object": "线性表"},
    {"subject": "数组", "predicate": "is-a", "object": "线性表"},
    {"subject": "广义表", "predicate": "is-a", "object": "线性表"},
    {"subject": "栈", "predicate": "has-property", "object": "操作限制在一端"},
    {"subject": "队列", "predicate": "has-property", "object": "操作限制在两端"},
    
    # 树和图的具体类型
    {"subject": "二叉树", "predicate": "is-a", "object": "树"},
    {"subject": "有向图", "predicate": "is-a", "object": "图"},
    {"subject": "无向图", "predicate": "is-a", "object": "图"},
    {"subject": "带权图", "predicate": "is-a", "object": "图"},
    
    # 数据类型相关
    {"subject": "抽象数据类型", "predicate": "synonym", "object": "ADT"},
    {"subject": "整型", "predicate": "is-a", "object": "数据类型"},
    {"subject": "实型", "predicate": "is-a", "object": "数据类型"},
    {"subject": "字符型", "predicate": "is-a", "object": "数据类型"},
    {"subject": "抽象数据类型", "predicate": "contains", "object": "数据对象"},
    {"subject": "抽象数据类型", "predicate": "contains", "object": "数据关系"},
    {"subject": "抽象数据类型", "predicate": "contains", "object": "基本操作"},
    
    # 复数ADT示例
    {"subject": "复数", "predicate": "is-a", "object": "抽象数据类型"},
    {"subject": "复数", "predicate": "contains", "object": "实部"},
    {"subject": "复数", "predicate": "contains", "object": "虚部"},
    
    # 语言和实现
    {"subject": "类C语言", "predicate": "based-on", "object": "C语言"},
    {"subject": "抽象数据类型", "predicate": "implemented-by", "object": "C++"},
    {"subject": "C++", "predicate": "supports", "object": "引用参数"},
    {"subject": "new", "predicate": "uses", "object": "动态内存分配"},
    {"subject": "delete", "predicate": "uses", "object": "动态内存释放"},
    
    # 控制结构分类
    {"subject": "if语句", "predicate": "is-a", "object": "选择语句"},
    {"subject": "switch语句", "predicate": "is-a", "object": "选择语句"},
    {"subject": "for循环", "predicate": "is-a", "object": "循环语句"},
    {"subject": "while循环", "predicate": "is-a", "object": "循环语句"},
    {"subject": "do-while循环", "predicate": "is-a", "object": "循环语句"},
    
    # 历史和著作
    {"subject": "D.E.Knuth", "predicate": "proposed-in", "object": "计算机程序设计艺术"},
    {"subject": "Wirth", "predicate": "proposed-in", "object": "算法+数据结构=程序"},
    {"subject": "数据结构", "predicate": "proposed-in", "object": "1968年"},
    
    # 学科关系
    {"subject": "数据结构", "predicate": "prerequisite-for", "object": "操作系统"},
    {"subject": "数据结构", "predicate": "prerequisite-for", "object": "编译原理"},
    {"subject": "数据结构", "predicate": "applied-in", "object": "信息检索"},
    
    # 实现关系
    {"subject": "线性表", "predicate": "implemented-by", "object": "顺序存储结构"},
    {"subject": "线性表", "predicate": "implemented-by", "object": "链式存储结构"},
    {"subject": "typedef", "predicate": "uses", "object": "定义数据类型"},
    {"subject": "Status", "predicate": "uses", "object": "函数返回值"},
    {"subject": "ElemType", "predicate": "uses", "object": "数据元素类型"},
]

# 添加实体和关系到annotations
annotations["entities"] = entities
annotations["relations"] = relations

# 统计信息
entity_types = {}
relation_types = {}

for entity in entities:
    entity_type = entity["type"]
    entity_types[entity_type] = entity_types.get(entity_type, 0) + 1

for relation in relations:
    rel_type = relation["predicate"]
    relation_types[rel_type] = relation_types.get(rel_type, 0) + 1

annotations["statistics"] = {
    "total_entities": len(entities),
    "total_relations": len(relations),
    "entity_types": entity_types,
    "relation_types": relation_types
}

# 保存到文件
output_file = "output/txt/annotations.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(annotations, f, ensure_ascii=False, indent=2)

print(f"标注完成！")
print(f"总实体数: {len(entities)}")
print(f"总关系数: {len(relations)}")
print(f"实体类型: {entity_types}")
print(f"关系类型: {relation_types}")
print(f"已保存到: {output_file}")

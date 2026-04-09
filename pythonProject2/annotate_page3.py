"""
为第3个文件 page_011_015.txt 添加详细标注
进度: 3/60 (5%)
"""
import json

print("=" * 60)
print("标注进度: 第 3 个文件 / 共 60 个文件 (5%)")
print("文件名: page_011_015.txt")
print("=" * 60)

# 读取现有标注
with open('output/txt/annotations.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 添加文件信息
data['files']['page_011_015.txt'] = {
    'page_range': '11-15',
    'description': '第1章绪论：数据结构历史、基本概念详解、数据类型、抽象数据类型'
}

# 新增实体（76个）
new_entities = [
    {'id': 'E070', 'name': '网络工程图', 'type': '应用案例', 'file': 'page_011_015.txt'},
    {'id': 'E071', 'name': '网络通信图', 'type': '应用案例', 'file': 'page_011_015.txt'},
    {'id': 'E072', 'name': '查找', 'type': '基本操作', 'file': 'page_011_015.txt'},
    {'id': 'E073', 'name': '插入', 'type': '基本操作', 'file': 'page_011_015.txt'},
    {'id': 'E074', 'name': '删除', 'type': '基本操作', 'file': 'page_011_015.txt'},
    {'id': 'E075', 'name': '数学方程', 'type': '数学模型', 'file': 'page_011_015.txt'},
    {'id': 'E076', 'name': '数学模型', 'type': '基本概念', 'file': 'page_011_015.txt'},
    {'id': 'E077', 'name': '1968年', 'type': '时间', 'file': 'page_011_015.txt'},
    {'id': 'E078', 'name': '基本算法', 'type': '著作', 'file': 'page_011_015.txt'},
    {'id': 'E079', 'name': '结构化程序设计', 'type': '方法学', 'file': 'page_011_015.txt'},
    {'id': 'E080', 'name': '程序设计方法学', 'type': '学科', 'file': 'page_011_015.txt'},
    {'id': 'E081', 'name': '算法', 'type': '基本概念', 'file': 'page_011_015.txt'},
    {'id': 'E082', 'name': '程序', 'type': '基本概念', 'file': 'page_011_015.txt'},
    {'id': 'E083', 'name': '计算机硬件', 'type': '学科领域', 'file': 'page_011_015.txt'},
    {'id': 'E084', 'name': '计算机软件', 'type': '学科领域', 'file': 'page_011_015.txt'},
    {'id': 'E085', 'name': '编码理论', 'type': '研究领域', 'file': 'page_011_015.txt'},
    {'id': 'E086', 'name': '存储装置', 'type': '硬件概念', 'file': 'page_011_015.txt'},
    {'id': 'E087', 'name': '存取方法', 'type': '技术方法', 'file': 'page_011_015.txt'},
    {'id': 'E088', 'name': '编译程序', 'type': '系统软件', 'file': 'page_011_015.txt'},
    {'id': 'E089', 'name': '存储器', 'type': '硬件概念', 'file': 'page_011_015.txt'},
    {'id': 'E090', 'name': '数学', 'type': '学科', 'file': 'page_011_015.txt'},
    {'id': 'E091', 'name': '元素', 'type': '基本概念', 'file': 'page_011_015.txt'},
    {'id': 'E092', 'name': '整数', 'type': '数据类型', 'file': 'page_011_015.txt'},
    {'id': 'E093', 'name': '实数', 'type': '数据类型', 'file': 'page_011_015.txt'},
    {'id': 'E094', 'name': '图形', 'type': '数据类型', 'file': 'page_011_015.txt'},
    {'id': 'E095', 'name': '图像', 'type': '数据类型', 'file': 'page_011_015.txt'},
    {'id': 'E096', 'name': '声音', 'type': '数据类型', 'file': 'page_011_015.txt'},
    {'id': 'E097', 'name': '动画', 'type': '数据类型', 'file': 'page_011_015.txt'},
    {'id': 'E098', 'name': '学生记录', 'type': '数据元素示例', 'file': 'page_011_015.txt'},
    {'id': 'E099', 'name': '棋盘格局', 'type': '数据元素示例', 'file': 'page_011_015.txt'},
    {'id': 'E100', 'name': '顶点', 'type': '数据元素示例', 'file': 'page_011_015.txt'},
    {'id': 'E101', 'name': '学号', 'type': '数据项', 'file': 'page_011_015.txt'},
    {'id': 'E102', 'name': '姓名', 'type': '数据项', 'file': 'page_011_015.txt'},
    {'id': 'E103', 'name': '性别', 'type': '数据项', 'file': 'page_011_015.txt'},
    {'id': 'E104', 'name': '整数集', 'type': '数据对象示例', 'file': 'page_011_015.txt'},
    {'id': 'E105', 'name': '字母字符集', 'type': '数据对象示例', 'file': 'page_011_015.txt'},
    {'id': 'E106', 'name': '学生基本信息表', 'type': '数据对象示例', 'file': 'page_011_015.txt'},
    {'id': 'E107', 'name': '关系', 'type': '基本概念', 'file': 'page_011_015.txt'},
    {'id': 'E108', 'name': '逻辑关系', 'type': '基本概念', 'file': 'page_011_015.txt'},
    {'id': 'E109', 'name': '一对一关系', 'type': '关系类型', 'file': 'page_011_015.txt'},
    {'id': 'E110', 'name': '一对多关系', 'type': '关系类型', 'file': 'page_011_015.txt'},
    {'id': 'E111', 'name': '多对多关系', 'type': '关系类型', 'file': 'page_011_015.txt'},
    {'id': 'E112', 'name': '结点', 'type': '基本概念', 'file': 'page_011_015.txt'},
    {'id': 'E113', 'name': '后继指针', 'type': '存储概念', 'file': 'page_011_015.txt'},
    {'id': 'E114', 'name': '后继结点', 'type': '存储概念', 'file': 'page_011_015.txt'},
    {'id': 'E115', 'name': '首地址', 'type': '存储概念', 'file': 'page_011_015.txt'},
    {'id': 'E116', 'name': '结构体', 'type': '数据类型', 'file': 'page_011_015.txt'},
    {'id': 'E117', 'name': '取值范围', 'type': '类型属性', 'file': 'page_011_015.txt'},
    {'id': 'E118', 'name': '存储方式', 'type': '类型属性', 'file': 'page_011_015.txt'},
    {'id': 'E119', 'name': '运算', 'type': '类型属性', 'file': 'page_011_015.txt'},
    {'id': 'E120', 'name': '加法', 'type': '算术运算', 'file': 'page_011_015.txt'},
    {'id': 'E121', 'name': '减法', 'type': '算术运算', 'file': 'page_011_015.txt'},
    {'id': 'E122', 'name': '乘法', 'type': '算术运算', 'file': 'page_011_015.txt'},
    {'id': 'E123', 'name': '除法', 'type': '算术运算', 'file': 'page_011_015.txt'},
    {'id': 'E124', 'name': '取模', 'type': '算术运算', 'file': 'page_011_015.txt'},
    {'id': 'E125', 'name': '二进制', 'type': '编码方式', 'file': 'page_011_015.txt'},
    {'id': 'E126', 'name': '十进制', 'type': '编码方式', 'file': 'page_011_015.txt'},
    {'id': 'E127', 'name': '汇编语言', 'type': '编程语言', 'file': 'page_011_015.txt'},
    {'id': 'E128', 'name': '高级语言', 'type': '编程语言', 'file': 'page_011_015.txt'},
    {'id': 'E129', 'name': '基本操作', 'type': 'ADT组成部分', 'file': 'page_011_015.txt'},
    {'id': 'E130', 'name': '数据关系', 'type': 'ADT组成部分', 'file': 'page_011_015.txt'},
    {'id': 'E131', 'name': '赋值参数', 'type': '参数类型', 'file': 'page_011_015.txt'},
    {'id': 'E132', 'name': '初始条件', 'type': 'ADT操作属性', 'file': 'page_011_015.txt'},
    {'id': 'E133', 'name': '操作结果', 'type': 'ADT操作属性', 'file': 'page_011_015.txt'},
    {'id': 'E134', 'name': '面向对象', 'type': '编程范式', 'file': 'page_011_015.txt'},
    {'id': 'E135', 'name': '信息隐藏', 'type': '设计原则', 'file': 'page_011_015.txt'},
    {'id': 'E136', 'name': '封装', 'type': '设计原则', 'file': 'page_011_015.txt'},
    {'id': 'E137', 'name': '类', 'type': '编程概念', 'file': 'page_011_015.txt'},
    {'id': 'E138', 'name': '对象', 'type': '编程概念', 'file': 'page_011_015.txt'},
    {'id': 'E139', 'name': '类的实例', 'type': '编程概念', 'file': 'page_011_015.txt'},
    {'id': 'E140', 'name': '概念层', 'type': '抽象层次', 'file': 'page_011_015.txt'},
    {'id': 'E141', 'name': '实现层', 'type': '抽象层次', 'file': 'page_011_015.txt'},
    {'id': 'E142', 'name': '应用层', 'type': '抽象层次', 'file': 'page_011_015.txt'},
    {'id': 'E143', 'name': '籍贯', 'type': '数据项', 'file': 'page_011_015.txt'},
    {'id': 'E144', 'name': '专业', 'type': '数据项', 'file': 'page_011_015.txt'},
    {'id': 'E145', 'name': '边', 'type': '图概念', 'file': 'page_011_015.txt'},
]

# 新增关系（90个）
new_relations = [
    {'subject': '网络工程图', 'predicate': 'abstracts-to', 'object': '图'},
    {'subject': '网络通信图', 'predicate': 'abstracts-to', 'object': '图'},
    {'subject': '查找', 'predicate': 'applied-in', 'object': '数据结构'},
    {'subject': '插入', 'predicate': 'applied-in', 'object': '数据结构'},
    {'subject': '删除', 'predicate': 'applied-in', 'object': '数据结构'},
    {'subject': '非数值计算问题', 'predicate': 'uses', 'object': '数据结构'},
    {'subject': '数值计算问题', 'predicate': 'uses', 'object': '数学方程'},
    {'subject': '数据结构', 'predicate': 'is-a', 'object': '数学模型'},
    {'subject': '数据结构', 'predicate': 'proposed-in', 'object': '1968年'},
    {'subject': 'D.E.Knuth', 'predicate': 'proposed-in', 'object': '基本算法'},
    {'subject': '基本算法', 'predicate': 'is-a', 'object': '计算机程序设计艺术'},
    {'subject': '结构化程序设计', 'predicate': 'is-a', 'object': '程序设计方法学'},
    {'subject': '算法+数据结构=程序', 'predicate': 'contains', 'object': '算法'},
    {'subject': '算法+数据结构=程序', 'predicate': 'contains', 'object': '数据结构'},
    {'subject': '算法+数据结构=程序', 'predicate': 'contains', 'object': '程序'},
    {'subject': '数据结构', 'predicate': 'applied-in', 'object': '计算机硬件'},
    {'subject': '数据结构', 'predicate': 'applied-in', 'object': '计算机软件'},
    {'subject': '编码理论', 'predicate': 'is-a', 'object': '计算机硬件'},
    {'subject': '存储装置', 'predicate': 'is-a', 'object': '计算机硬件'},
    {'subject': '存取方法', 'predicate': 'is-a', 'object': '计算机硬件'},
    {'subject': '编译程序', 'predicate': 'is-a', 'object': '计算机软件'},
    {'subject': '操作系统', 'predicate': 'is-a', 'object': '计算机软件'},
    {'subject': '编译程序', 'predicate': 'uses', 'object': '存储器'},
    {'subject': '操作系统', 'predicate': 'uses', 'object': '存储器'},
    {'subject': '数据结构', 'predicate': 'depends-on', 'object': '数学'},
    {'subject': '数据结构', 'predicate': 'depends-on', 'object': '计算机硬件'},
    {'subject': '数据结构', 'predicate': 'depends-on', 'object': '计算机软件'},
    {'subject': '元素', 'predicate': 'synonym', 'object': '数据元素'},
    {'subject': '整数', 'predicate': 'is-a', 'object': '数据'},
    {'subject': '实数', 'predicate': 'is-a', 'object': '数据'},
    {'subject': '图形', 'predicate': 'is-a', 'object': '数据'},
    {'subject': '图像', 'predicate': 'is-a', 'object': '数据'},
    {'subject': '声音', 'predicate': 'is-a', 'object': '数据'},
    {'subject': '动画', 'predicate': 'is-a', 'object': '数据'},
    {'subject': '学生记录', 'predicate': 'is-a', 'object': '数据元素'},
    {'subject': '棋盘格局', 'predicate': 'is-a', 'object': '数据元素'},
    {'subject': '顶点', 'predicate': 'is-a', 'object': '数据元素'},
    {'subject': '学号', 'predicate': 'is-a', 'object': '数据项'},
    {'subject': '姓名', 'predicate': 'is-a', 'object': '数据项'},
    {'subject': '性别', 'predicate': 'is-a', 'object': '数据项'},
    {'subject': '籍贯', 'predicate': 'is-a', 'object': '数据项'},
    {'subject': '专业', 'predicate': 'is-a', 'object': '数据项'},
    {'subject': '学生记录', 'predicate': 'contains', 'object': '学号'},
    {'subject': '学生记录', 'predicate': 'contains', 'object': '姓名'},
    {'subject': '学生记录', 'predicate': 'contains', 'object': '性别'},
    {'subject': '学生记录', 'predicate': 'contains', 'object': '籍贯'},
    {'subject': '学生记录', 'predicate': 'contains', 'object': '专业'},
    {'subject': '整数集', 'predicate': 'is-a', 'object': '数据对象'},
    {'subject': '字母字符集', 'predicate': 'is-a', 'object': '数据对象'},
    {'subject': '学生基本信息表', 'predicate': 'is-a', 'object': '数据对象'},
    {'subject': '逻辑关系', 'predicate': 'synonym', 'object': '关系'},
    {'subject': '一对一关系', 'predicate': 'is-a', 'object': '逻辑关系'},
    {'subject': '一对多关系', 'predicate': 'is-a', 'object': '逻辑关系'},
    {'subject': '多对多关系', 'predicate': 'is-a', 'object': '逻辑关系'},
    {'subject': '线性结构', 'predicate': 'has-property', 'object': '一对一关系'},
    {'subject': '树结构', 'predicate': 'has-property', 'object': '一对多关系'},
    {'subject': '图结构', 'predicate': 'has-property', 'object': '多对多关系'},
    {'subject': '链式存储结构', 'predicate': 'uses', 'object': '结点'},
    {'subject': '结点', 'predicate': 'contains', 'object': '后继指针'},
    {'subject': '后继指针', 'predicate': 'uses', 'object': '首地址'},
    {'subject': '后继指针', 'predicate': 'uses', 'object': '后继结点'},
    {'subject': '结构体', 'predicate': 'is-a', 'object': '数据类型'},
    {'subject': '数据类型', 'predicate': 'has-property', 'object': '取值范围'},
    {'subject': '数据类型', 'predicate': 'has-property', 'object': '存储方式'},
    {'subject': '数据类型', 'predicate': 'has-property', 'object': '运算'},
    {'subject': '加法', 'predicate': 'is-a', 'object': '运算'},
    {'subject': '减法', 'predicate': 'is-a', 'object': '运算'},
    {'subject': '乘法', 'predicate': 'is-a', 'object': '运算'},
    {'subject': '除法', 'predicate': 'is-a', 'object': '运算'},
    {'subject': '取模', 'predicate': 'is-a', 'object': '运算'},
    {'subject': '整型', 'predicate': 'supports', 'object': '加法'},
    {'subject': '整型', 'predicate': 'supports', 'object': '取模'},
    {'subject': '实型', 'predicate': 'supports', 'object': '加法'},
    {'subject': '十进制', 'predicate': 'abstracts-to', 'object': '二进制'},
    {'subject': '汇编语言', 'predicate': 'uses', 'object': '十进制'},
    {'subject': '高级语言', 'predicate': 'uses', 'object': '数据类型'},
    {'subject': 'C语言', 'predicate': 'is-a', 'object': '高级语言'},
    {'subject': 'C++', 'predicate': 'is-a', 'object': '高级语言'},
    {'subject': '抽象数据类型', 'predicate': 'contains', 'object': '基本操作'},
    {'subject': '抽象数据类型', 'predicate': 'contains', 'object': '数据关系'},
    {'subject': '引用参数', 'predicate': 'is-a', 'object': '参数类型'},
    {'subject': '赋值参数', 'predicate': 'is-a', 'object': '参数类型'},
    {'subject': '基本操作', 'predicate': 'has-property', 'object': '初始条件'},
    {'subject': '基本操作', 'predicate': 'has-property', 'object': '操作结果'},
    {'subject': '抽象数据类型', 'predicate': 'supports', 'object': '面向对象'},
    {'subject': '面向对象', 'predicate': 'supports', 'object': '信息隐藏'},
    {'subject': '面向对象', 'predicate': 'supports', 'object': '封装'},
    {'subject': 'C++', 'predicate': 'supports', 'object': '类'},
    {'subject': '类', 'predicate': 'implemented-by', 'object': '抽象数据类型'},
    {'subject': '对象', 'predicate': 'is-a', 'object': '类的实例'},
    {'subject': '类的实例', 'predicate': 'synonym', 'object': '对象'},
    {'subject': '抽象数据类型', 'predicate': 'is-a', 'object': '概念层'},
    {'subject': '类', 'predicate': 'is-a', 'object': '实现层'},
    {'subject': '对象', 'predicate': 'is-a', 'object': '应用层'},
    {'subject': '有向图', 'predicate': 'contains', 'object': '边'},
    {'subject': '无向图', 'predicate': 'contains', 'object': '边'},
]

# 添加到现有数据
data['entities'].extend(new_entities)
data['relations'].extend(new_relations)

# 更新统计
entity_types = {}
relation_types = {}
for entity in data['entities']:
    entity_type = entity['type']
    entity_types[entity_type] = entity_types.get(entity_type, 0) + 1
for relation in data['relations']:
    rel_type = relation['predicate']
    relation_types[rel_type] = relation_types.get(rel_type, 0) + 1

data['statistics'] = {
    'total_entities': len(data['entities']),
    'total_relations': len(data['relations']),
    'entity_types': entity_types,
    'relation_types': relation_types
}

# 保存
with open('output/txt/annotations.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f'\n[OK] 标注完成！')
print(f'[OK] 新增实体: {len(new_entities)}个')
print(f'[OK] 新增关系: {len(new_relations)}个')
print(f'[OK] 总实体数: {len(data["entities"])}')
print(f'[OK] 总关系数: {len(data["relations"])}')
print(f'\n已保存到: output/txt/annotations.json')

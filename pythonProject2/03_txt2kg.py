import os, re, json, jieba
from config import TXT_DIR, JSON_DIR

# 自定义词典，保证专业词不被切错
jieba.load_userdict('data/user_dict.txt')   # 可选，内容如：二叉树 1000\nB+树 1000

def extract_triples(text):
    triples = []
    # 1) 定义模式
    pat1 = re.compile(r'(.+?)是(.+?)[，。]')          # 是关系
    pat2 = re.compile(r'(.+?)的时间复杂度为([OΩΘ][^\s，。]+)')  # 复杂度
    pat3 = re.compile(r'(.+?)由(.+?)组成')            # 组成
    for s, o in pat1.findall(text):
        triples.append({'subject': s.strip(), 'predicate': '是', 'object': o.strip()})
    for s, o in pat2.findall(text):
        triples.append({'subject': s.strip(), 'predicate': '时间复杂度', 'object': o.strip()})
    for s, o in pat3.findall(text):
        triples.append({'subject': s.strip(), 'predicate': '组成', 'object': o.strip()})
    return triples

def batch_extract():
    all_kg = []
    for txt in sorted(os.listdir(TXT_DIR)):
        with open(os.path.join(TXT_DIR, txt), encoding='utf-8') as f:
            text = f.read()
        kg = extract_triples(text)
        all_kg.extend(kg)
    # 保存
    with open(os.path.join(JSON_DIR, 'kg.json'), 'w', encoding='utf-8') as f:
        json.dump(all_kg, f, ensure_ascii=False, indent=2)
    print(f'[OK] 共抽取 {len(all_kg)} 条三元组')

if __name__ == '__main__':
    batch_extract()
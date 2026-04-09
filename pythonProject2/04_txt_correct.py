"""
文本校正模块
1. 根据图片自动校正识别错误或漏掉的部分
2. 根据数据结构知识校正识别不通顺的部分
3. 删除与数据结构课程完全无关且与教材基础信息完全无关的内容
"""

import os
import re
from config import IMG_DIR, TXT_DIR

# 数据结构术语词典 - 用于校正常见OCR错误
TERM_CORRECTIONS = {
    # 常见OCR错误校正
    '对讲树': '对弈树',
    '并字棋': '井字棋',
    '了路': '前言',
    '儿 人民邮电出版社': '由 人民邮电出版社',
    'n7yi++': 'n;i++',
    'j<=n7JjJ++': 'j<=n;j++',
    'k<=nyk++': 'k<=n;k++',
    'n7': 'n;',
    'nz?': 'n²',
    'm?': 'n²',
    'Ko)': 'f(n)',
    'KoD': 'f(n)',
    '妃': 'n²',
    '天': 'n²',
    '疡': 'n',
    '凡z)': 'f(n)',
    '几m': 'f(n)',
    'Ta': 'T(n)',
    'TUD': 'T(n)',
    '人)': 'f(n)',
    'K))': 'f(n)',
    'Ta = OUKD)': 'T(n) = O(f(n))',
    'Ta = O(K))': 'T(n) = O(f(n))',
    'TD = OUD)': 'T(n) = O(f(n))',
    'OUD)': 'O(f(n))',
    'O(K))': 'O(f(n))',
    'OUe)': 'O(n²)',
    'OUKD)': 'O(f(n))',
    '开一oo': 'n→∞',
    '形一co': 'n→∞',
    '壮': 'n',
    'z': 'n',
    '疾': 'm',
    '半次': 'n次',
    '径': 'n',
    '吕次': 'n次',
    '揪人': '插入',
    '揪在': '插入',
    '查访': '查找',
    'SS': '5',
    '35': '5',
    'LR': 'LA',
    'ELB': 'LB',
    'ELB 的表长分别为和mm': 'LB 的表长分别为 m 和 n',
    'ELB 的表长分别为和': 'LB 的表长分别为 m 和 n',
    'mm': 'm',
    'm x 1': 'm × n',
    # 字符串匹配相关
    '了7': 'T',
    '了': 'T',
    '守': 'i',
    '产1': 'T[1]',
    '3S.1ength': 'S.length',
    'T.1ength': 'T.length',
    'S.length': 'S.length',
    'T.length': 'T.length',
    'S[i]l.ch': 'S[i].ch',
    'T[j] .ch': 'T[j].ch',
    'i7++j7': 'i++;j++;',
    'fi=i-j+27j=17': 'i=i-j+2;j=1;',
    'T.Llengthy': 'T.length',
    'Indqex': 'Index',
    'BE': 'BF',
    '3S': 'S',
    '3.length': 'S.length',
    '主绅': '主串',
    # 回溯相关
    '回湖': '回溯',
    '回潮': '回溯',
    '荆': 'f',
    'E 指向': 'f 指向',
    'E个字符': 'i个字符',
    '第 荆个字符': '第 i 个字符',
    'cd[start]="177': 'cd[start]="1";',
    'cd[start]=\'"0\'': 'cd[start]="0";',
    'cd[start]="0\'': 'cd[start]="0";',
    'cd[start]="1\'': 'cd[start]="1";',
    'gcd[start]': 'cd[start]',
    'Hc': 'HC',
    '/V/for': '//for',
    '/7回潮': '//回溯',
    '/7回湖': '//回溯',
    # 哈夫曼相关
    '险夫曼': '哈夫曼',
    '前绥编码表': '哈夫曼编码表',
    '图 $.29': '图 5.29',
    '图 9.29': '图 5.29',
    '图 5.28': '图 5.28',
    'w= (5.29,7，8,14,23,3,1D)': 'w = (5,29,7,8,14,23,3,11)',
    '1D)': '11)',
    # 其他常见错误
    '中 分别': '① 分别',
    '和采': '如果',
    '和7 均分别': 'i 和 j 均分别',
    '和/分别指示': 'i 和 j 分别指示',
    '和/分别': 'i 和 j 分别',
    '和模式': '与模式',
    '和主绅': '与主串',
    '和模式 了中第一个字符': '与模式 T 中第一个字符',
    '和模式 7中的每个字符': '与模式 T 中的每个字符',
    '和模式 了中第一个字符相等的字符': '与模式 T 中第一个字符相等的字符',
}

# 无关内容过滤规则 - 删除这些模式的内容
IRRELEVANT_PATTERNS = [
    r'微信搜一搜',
    r'公众号[：:].*?回复',
    r'愚生浅末',
    r'思生浅未',
    r'电子书',
    r'狼\s*微信',
    r'CQ\s*思生',
    r'回复["""].*?["""]获取',
    r'^\s*网\s*$',
    r'^\s*名家系列\s*$',
    r'^\s*cl De\s*$',
    r'^\s*IT名区\s*$',
    r'^\s*FE Dag Fe\s*$',
    r'^\s*FE加\s*$',
    r'^\s*画面四.*?面甸四\s*$',
    r'^\s*四四加.*?加图轴\s*$',
    r'^\s*\[xD\s*$',
    r'^\s*区加\s*$',
    r'^\s*国回四\s*$',
    r'^\s*四国同\s*$',
]

# 乱码模式 - 删除明显的OCR乱码
GARBAGE_PATTERNS = [
    r'^\[[\|\|LULT\]]+\s*$',  # 单独的方括号乱码
    r'^[国面四回夯负色莉区加图轴]+$',  # 单独的汉字乱码
    r'^[LTFE]+$',  # 单独的字母乱码
    r'^[\[\]LTFE\s]+$',  # 方括号+字母乱码
]

# 数据结构相关关键词 - 用于判断内容是否相关
DS_KEYWORDS = [
    '数据结构', '算法', '线性表', '栈', '队列', '串', '数组', '广义表',
    '树', '二叉树', '图', '查找', '排序', '时间复杂度', '空间复杂度',
    '链表', '顺序表', '堆', '哈希', '散列', '遍历', '插入', '删除',
    '查找', '排序', '冒泡', '快速', '归并', '堆排序', '选择', '插入排序',
    '前序', '中序', '后序', '层次遍历', '深度', '广度', '最短路径',
    '最小生成树', '拓扑排序', '关键路径', '严蔚敏', 'C语言', '抽象数据类型',
    'ADT', '数据元素', '数据项', '数据对象', '存储结构', '逻辑结构',
    '物理结构', '顺序存储', '链式存储', '索引存储', '散列存储',
    '算法分析', '频度', '渐近', '大O', '空间复杂度', '时间复杂度',
    '第.*章', '第.*节', '例.*', '算法.*', '问题描述', '问题分析',
    '算法步骤', '算法描述', '算法分析', '实现', '代码', '程序',
    '人民邮电出版社', '编著', '责任编辑', '责任印制', '前言', '目录',
    '绪论', '应用', '案例', '实现', '操作', '函数', '变量', '指针',
]


def filter_irrelevant_content(text):
    """删除无关内容"""
    lines = text.split('\n')
    filtered_lines = []

    for i, line in enumerate(lines):
        line_stripped = line.strip()

        # 检查是否匹配无关内容模式
        is_irrelevant = False
        for pattern in IRRELEVANT_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                is_irrelevant = True
                break

        # 检查是否是乱码
        if not is_irrelevant:
            for pattern in GARBAGE_PATTERNS:
                if re.match(pattern, line):
                    is_irrelevant = True
                    break

        # 检查是否是明显的无关内容行（包含特定无关词汇）
        if not is_irrelevant:
            irrelevant_words = ['微信', '公众号', '回复', '电子书', '获取更多', '搜一搜', 
                              '愚生', '思生', '浅末', '浅未', 'CQ', '狼']
            if any(word in line for word in irrelevant_words):
                # 但如果整行包含数据结构相关内容，可能是误判
                if not any(keyword in line for keyword in ['数据结构', '算法', 'C语言']):
                    is_irrelevant = True

        if not is_irrelevant:
            filtered_lines.append(line)

    return '\n'.join(filtered_lines)


def correct_terms(text):
    """根据术语词典校正文本"""
    for wrong, correct in TERM_CORRECTIONS.items():
        text = text.replace(wrong, correct)
    return text


def correct_code_patterns(text):
    """校正代码中的常见OCR错误"""
    # 校正 for 循环中的分号错误
    text = re.sub(r'for\s*\(([^)]+)\)\s*([^{]+)', 
                  lambda m: f"for({m.group(1).replace('7', ';').replace('J', ';')}) {m.group(2)}",
                  text)
    
    # 校正变量名中的数字错误（分号）
    text = re.sub(r'([a-zA-Z])\s*7\s*([a-zA-Z])', r'\1;\2', text)
    text = re.sub(r'([a-zA-Z])\s*7\s*\+\+', r'\1++', text)
    text = re.sub(r'\+\+\s*([a-zA-Z])\s*7', r'++\1;', text)
    
    # 校正数组索引中的错误
    text = re.sub(r'\[([a-zA-Z])\s*7\s*([a-zA-Z])\]', r'[\1][\2]', text)
    
    # 校正 .length 错误
    text = re.sub(r'\.\s*1\s*ength', '.length', text, flags=re.IGNORECASE)
    text = re.sub(r'\.\s*L\s*length', '.length', text, flags=re.IGNORECASE)
    
    # 校正 .ch 错误
    text = re.sub(r'\]\s*l\s*\.\s*ch', '].ch', text)
    text = re.sub(r'\]\s*\.\s*ch', '].ch', text)
    
    # 校正 ++ 错误
    text = re.sub(r'([a-zA-Z])\s*\+\+\s*([a-zA-Z])\s*7', r'\1++;\2++', text)
    text = re.sub(r'([a-zA-Z])\s*7\s*\+\+\s*([a-zA-Z])\s*7', r'\1++;\2++', text)
    
    # 校正赋值语句中的分号
    text = re.sub(r'([a-zA-Z])\s*=\s*([^;]+)\s*7\s*([a-zA-Z])\s*=\s*([^;]+)\s*7', 
                  r'\1=\2;\3=\4;', text)
    
    # 校正字符串中的引号错误
    text = re.sub(r'=\s*"([^"]+)"\s*;', lambda m: f'="{m.group(1)}";', text)
    text = re.sub(r'=\s*"([^"]+)"\s*，', lambda m: f'="{m.group(1)}";', text)
    
    # 校正注释符号
    text = re.sub(r'//\s*([^/\n]+)', r'// \1', text)
    text = re.sub(r'/7', '//', text)
    text = re.sub(r'/V/', '//', text)
    
    return text


def correct_context(text):
    """根据上下文校正不通顺的部分"""
    # 校正常见的上下文错误
    corrections = [
        # 数学符号校正
        (r'lim\s*\(([^)]+)\)\s*=\s*lim', r'lim \1 = lim'),
        (r'([a-zA-Z])\s*一\s*([a-zA-Z])', r'\1→\2'),  # 箭头符号
        (r'([a-zA-Z])\s*趋向\s*([a-zA-Z])', r'\1→\2'),
        (r'([a-zA-Z])\s*充分大', r'\1 充分大'),
        
        # 算法描述校正
        (r'由\s*分别获取', r'① 分别获取'),
        (r'@\s*从', r'② 从'),
        (r'@\s*在', r'③ 在'),
        (r'@\s*如果', r'③ 如果'),
        (r'@\s*Sfilch', r'③ S[i].ch'),
        (r'@\s*若', r'④ 若'),
        
        # 标点符号校正
        (r'([a-zA-Z0-9])\s*，\s*([a-zA-Z0-9])', r'\1, \2'),  # 中文逗号改英文（在代码中）
        (r'([a-zA-Z0-9])\s*。\s*([a-zA-Z0-9])', r'\1. \2'),  # 中文句号改英文（在代码中）
        
        # 空格校正
        (r'([a-zA-Z])([，。])', r'\1\2'),  # 字母后直接跟中文标点
        (r'([，。])([a-zA-Z])', r'\1 \2'),  # 中文标点后加空格
        
        # 函数调用校正
        (r'([a-zA-Z_][a-zA-Z0-9_]*)\s*\(\s*([^)]+)\s*\)\s*;', r'\1(\2);'),
        
        # 变量名校正
        (r'\s+([ijklmn])\s+', r' \1 '),  # 单字母变量名前后空格
        (r'([ijklmn])\s*=\s*', r'\1 = '),  # 赋值语句空格
        
        # 字符串校正
        (r'主串\s*\$\s*', '主串 S '),
        (r'模式\s*了\s*', '模式 T '),
        (r'模式\s*7\s*', '模式 T '),
        (r'字符串S和了7', '字符串 S 和 T'),
        (r'字符串S和了', '字符串 S 和 T'),
        (r'主串\s*\$\s*中', '主串 S 中'),
        (r'主串\s*8\s*', '主串 S '),
        (r'主串\s*3\s*', '主串 S '),
        
        # 算法步骤编号校正
        (r'^中\s+', '① ', re.MULTILINE),
        (r'^@\s+', '② ', re.MULTILINE),
        
        # 括号校正
        (r'\(\s*六\+2\s*\)', '(i+1)'),
        (r'\(\s*产1\s*\)', '(T[1])'),
        
        # 其他上下文校正
        (r'([0-9])\s*，\s*([0-9])', r'\1, \2'),  # 数字间的逗号
        (r'([a-zA-Z])\s*\+\s*([0-9])', r'\1+\2'),  # 变量+数字
        (r'([0-9])\s*\+\s*([a-zA-Z])', r'\1+\2'),  # 数字+变量
    ]
    
    for correction in corrections:
        if len(correction) == 3:
            pattern, replacement, flags = correction
            text = re.sub(pattern, replacement, text, flags=flags)
        else:
            pattern, replacement = correction
            text = re.sub(pattern, replacement, text)
    
    return text


# ========== 图片OCR相关功能已注释（txt已校验，不需要根据图片校验） ==========
# def improve_ocr_with_paddleocr():
#     """使用PaddleOCR重新识别图片（如果可用）"""
#     try:
#         from paddleocr import PaddleOCR
#         ocr = PaddleOCR(use_angle_cls=True, lang='ch')
#         return ocr
#     except ImportError:
#         print('[INFO] PaddleOCR未安装，将使用原有OCR结果进行校正')
#         return None


# def re_ocr_image(img_path, paddle_ocr=None):
#     """重新OCR图片（如果PaddleOCR可用）"""
#     if paddle_ocr is None:
#         return None
#     
#     try:
#         result = paddle_ocr.ocr(img_path, cls=True)
#         if result and result[0]:
#             # 合并所有识别结果
#             text = '\n'.join([line[1][0] for line in result[0]])
#             return text
#     except Exception as e:
#         print(f'[WARN] 重新OCR失败 {img_path}: {e}')
#     
#     return None


def correct_text_file(txt_path, img_path=None, paddle_ocr=None):
    """校正单个文本文件"""
    # 读取原始文本
    with open(txt_path, 'r', encoding='utf-8') as f:
        original_text = f.read()
    
    # ========== 图片OCR相关代码已注释（txt已校验，不需要根据图片校验） ==========
    # # 如果PaddleOCR可用且图片存在，尝试重新OCR
    # if img_path and os.path.exists(img_path) and paddle_ocr:
    #     new_text = re_ocr_image(img_path, paddle_ocr)
    #     if new_text and len(new_text.strip()) > len(original_text.strip()) * 0.8:
    #         # 如果新OCR结果合理，使用新结果
    #         original_text = new_text
    
    # 1. 过滤无关内容
    text = filter_irrelevant_content(original_text)
    
    # 2. 术语校正
    text = correct_terms(text)
    
    # 3. 代码模式校正
    text = correct_code_patterns(text)
    
    # 4. 上下文校正
    text = correct_context(text)
    
    # 清理多余空行（保留最多2个连续空行）
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # 保存校正后的文本
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(text)
    
    return text


def correct_range(start_page, end_page):
    """逐张校正指定范围的图片（从start_page到end_page，包含两端）"""
    print(f'[INFO] 开始校正第 {start_page} 到第 {end_page} 张图片...')
    
    # ========== 图片OCR相关代码已注释（txt已校验，不需要根据图片校验） ==========
    # # 尝试初始化PaddleOCR
    # paddle_ocr = improve_ocr_with_paddleocr()
    paddle_ocr = None  # 不再使用图片OCR
    
    total = end_page - start_page + 1
    
    for page_num in range(start_page, end_page + 1):
        txt_file = f'page_{page_num:03d}.txt'
        # img_file = f'page_{page_num:03d}.jpg'  # 不再需要图片路径
        txt_path = os.path.join(TXT_DIR, txt_file)
        # img_path = os.path.join(IMG_DIR, img_file)  # 不再需要图片路径
        img_path = None  # 不再使用图片路径
        
        if not os.path.exists(txt_path):
            print(f'[WARN] 跳过 {txt_file}：文件不存在')
            continue
        
        try:
            print(f'\n[处理] 第 {page_num} 页文本 ({txt_file})...')
            
            # 读取原始文本
            with open(txt_path, 'r', encoding='utf-8') as f:
                original_text = f.read()
            original_length = len(original_text.strip())
            
            # 校正文本（不再使用图片路径和OCR）
            corrected_text = correct_text_file(txt_path, img_path=None, paddle_ocr=None)
            corrected_length = len(corrected_text.strip())
            
            # 显示结果
            print(f'  [原始] {original_length} 字符')
            print(f'  [校正] {corrected_length} 字符')
            if original_length > 0:
                change_rate = (corrected_length - original_length) / original_length * 100
                print(f'  [变化] {change_rate:+.1f}%')
            
            # 显示前几行预览
            preview_lines = corrected_text.split('\n')[:5]
            print(f'  [预览] {chr(10).join("    " + line[:60] for line in preview_lines if line.strip())}')
            
        except Exception as e:
            print(f'[ERROR] 处理 {txt_file} 时出错: {e}')
            import traceback
            traceback.print_exc()
    
    print(f'\n[OK] 共处理 {total} 页文本')


def batch_correct():
    """批量校正所有文本文件"""
    print('[INFO] 开始校正文本文件...')
    
    # ========== 图片OCR相关代码已注释（txt已校验，不需要根据图片校验） ==========
    # # 尝试初始化PaddleOCR
    # paddle_ocr = improve_ocr_with_paddleocr()
    paddle_ocr = None  # 不再使用图片OCR
    
    txt_files = sorted([f for f in os.listdir(TXT_DIR) if f.endswith('.txt')])
    total = len(txt_files)
    
    for idx, txt_file in enumerate(txt_files, 1):
        txt_path = os.path.join(TXT_DIR, txt_file)
        # img_file = txt_file.replace('.txt', '.jpg')  # 不再需要图片路径
        # img_path = os.path.join(IMG_DIR, img_file)  # 不再需要图片路径
        img_path = None  # 不再使用图片路径
        
        try:
            correct_text_file(txt_path, img_path, paddle_ocr)
            if idx % 50 == 0:
                print(f'[进度] {idx}/{total} 已完成')
        except Exception as e:
            print(f'[ERROR] 处理 {txt_file} 时出错: {e}')
    
    print(f'[OK] 共校正 {total} 个文本文件')


if __name__ == '__main__':
    # ========== 文本校正功能已注释（txt已校验，不需要根据图片校验） ==========
    # 如需单独运行文本校正，可取消下面的注释
    # correct_range(6, 50)
    print('[INFO] 文本校正功能已禁用（txt已校验）。如需使用，请直接调用 correct_range() 或 batch_correct() 函数')

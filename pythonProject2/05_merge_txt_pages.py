"""
将教材 txt 进行分页合并：

规则：
- 以页号尾数为 1 或 6 的页作为“主页”（x1、x6）
- 每个主页向后合并 4 页内容，即：
  - x1 合并 x1 ~ x5
  - x6 合并 x6 ~ x10
  - 11 合并 11 ~ 15
  - 16 合并 16 ~ 20
  - 以此类推……
- 被合并进主页的其它页，其 txt 内容置空

合并后的效果：
- 每 10 页内，只需要阅读 x1 或 x6，即可看到这一段 5 页的合并内容
"""

import os
from typing import List

from config import TXT_DIR


def get_existing_pages() -> List[int]:
    """扫描 TXT_DIR 下的 page_XXX.txt，返回已存在的页号列表（升序）。"""
    pages = []
    for name in os.listdir(TXT_DIR):
        if not name.startswith("page_") or not name.endswith(".txt"):
            continue
        num_part = name[5:-4]  # "page_XXX.txt" -> "XXX"
        if num_part.isdigit():
            pages.append(int(num_part))
    return sorted(pages)


def merge_block(main_page: int, max_page: int) -> None:
    """
    处理一个以 main_page 为主页的 5 页块：
    - 合并 main_page ~ min(main_page+4, max_page) 的内容到 main_page
    - 对被合并的其它页写入空内容
    """
    start = main_page
    end = min(main_page + 4, max_page)

    merged_parts: List[str] = []

    for p in range(start, end + 1):
        file_name = f"page_{p:03d}.txt"
        file_path = os.path.join(TXT_DIR, file_name)
        if not os.path.exists(file_path):
            # 不存在则跳过
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()

        if content:
            # 简单直接拼接，中间空一行
            merged_parts.append(content)

    # 将合并结果写回主页
    main_file = os.path.join(TXT_DIR, f"page_{start:03d}.txt")
    merged_text = "\n\n".join(merged_parts)
    with open(main_file, "w", encoding="utf-8") as f:
        f.write(merged_text)

    # 将被合并的其它页清空
    for p in range(start + 1, end + 1):
        file_name = f"page_{p:03d}.txt"
        file_path = os.path.join(TXT_DIR, file_name)
        if not os.path.exists(file_path):
            continue
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("")  # 置空


def merge_all():
    """
    按照规则合并所有页：
    - 找到现有的最小、最大页号
    - 对所有尾数为 1 或 6 的页，执行合并
    """
    pages = get_existing_pages()
    if not pages:
        print("[WARN] TXT_DIR 下未找到任何 page_XXX.txt 文件")
        return

    min_page = pages[0]
    max_page = pages[-1]

    print(f"[INFO] 发现页号范围：{min_page} ~ {max_page}")

    # 遍历所有候选主页（页号以 1 或 6 结尾）
    for p in range(min_page, max_page + 1):
        if p % 10 in (1, 6):
            print(f"[合并] 主页 page_{p:03d}.txt，合并 {p} ~ {min(p+4, max_page)} 页")
            merge_block(p, max_page)

    print("[OK] 合并完成：每 10 页仅 x1 / x6 保留合并内容，其余被合并页已置空")


if __name__ == "__main__":
    merge_all()


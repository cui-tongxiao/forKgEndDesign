"""
将已合并好的主页页文件改名为区间形式，并删除中间被合并的空页。

规则假设：
- 你已经运行过合并脚本（例如 05_merge_txt_pages.py），
  使得：
  - x1 页包含 x1~x5 的内容，其余 x2~x5 已被清空；
  - x6 页包含 x6~x10 的内容，其余 x7~x10 已被清空；
  - 以此类推，直到最后一页（不足 5 页则合并到最后一页）。

本脚本效果：
- 将：
    page_001.txt 重命名为 page_001_005.txt
    page_006.txt 重命名为 page_006_010.txt
    page_011.txt 重命名为 page_011_015.txt
    ...
  最后一块不足 5 页时，例如 276~279，则重命名为 page_276_279.txt
- 同时删除被合并进来的中间空页（x1 的 2~5 页，x6 的 7~10 页等）。
"""

import os
from typing import List, Tuple

from config import TXT_DIR


def list_simple_page_files() -> List[Tuple[int, str]]:
    """
    列出形如 page_XXX.txt 的文件（不包含已经重命名为 page_XXX_YYY.txt 的）。

    返回列表元素为 (页号, 文件名)，按页号升序。
    """
    result: List[Tuple[int, str]] = []
    for name in os.listdir(TXT_DIR):
        if not (name.startswith("page_") and name.endswith(".txt")):
            continue

        core = name[5:-4]  # 去掉 'page_' 和 '.txt'

        # 只处理纯 3 位数字的（例如 '001'），排除 '001_005' 这种已经重命名过的
        if len(core) == 3 and core.isdigit():
            page_num = int(core)
            result.append((page_num, name))

    return sorted(result, key=lambda x: x[0])


def file_is_empty(path: str) -> bool:
    """判断文件是否为空或仅包含空白字符。"""
    if not os.path.exists(path):
        return True
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return not content.strip()


def rename_and_cleanup():
    pages = list_simple_page_files()
    if not pages:
        print("[WARN] 未找到任何简单形式的 page_XXX.txt 文件（可能已全部重命名过）")
        return

    all_page_nums = [p for p, _ in pages]
    min_page = all_page_nums[0]
    max_page = all_page_nums[-1]

    print(f"[INFO] 简单页号范围：{min_page} ~ {max_page}")

    for page_num, filename in pages:
        # 只处理 x1 或 x6 页
        if page_num % 10 not in (1, 6):
            continue

        start = page_num
        end = min(start + 4, max_page)

        main_path = os.path.join(TXT_DIR, filename)

        # 如果主页本身是空的，就跳过，说明可能尚未做过合并或是空白页
        if file_is_empty(main_path):
            print(f"[跳过] 主页 page_{start:03d}.txt 为空，未重命名")
            continue

        # 构造新的文件名：page_xxx_yyy.txt
        new_name = f"page_{start:03d}_{end:03d}.txt"
        new_path = os.path.join(TXT_DIR, new_name)

        # 避免覆盖已有文件
        if os.path.exists(new_path):
            print(f"[跳过] 目标文件已存在：{new_name}，请手动检查")
        else:
            os.rename(main_path, new_path)
            print(f"[重命名] {filename} -> {new_name}")

        # 删除中间被合并的空文件
        for p in range(start + 1, end + 1):
            mid_name = f"page_{p:03d}.txt"
            mid_path = os.path.join(TXT_DIR, mid_name)
            if not os.path.exists(mid_path):
                continue
            if file_is_empty(mid_path):
                os.remove(mid_path)
                print(f"  [删除空页] {mid_name}")
            else:
                print(f"  [保留非空页] {mid_name}（检测到仍有内容，请人工确认是否应当被合并）")

    print("[OK] 重命名及空文件删除处理完成")


if __name__ == "__main__":
    rename_and_cleanup()


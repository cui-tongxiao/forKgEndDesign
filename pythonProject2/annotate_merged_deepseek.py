"""
对 merged_deepseek 目录下合并 TXT 做与 experimentData/annotations.json 同构的实体-关系标注。

策略（质量优先）：
- 按行首 ## 标题切分为「节」，每节独立标注后再合并；避免整书一次塞入规则器导致噪声爆炸。
- 实体：以参考 annotations.json 中的 (text, type) 为词典主来源，按词长降序做非重叠匹配；辅以少量英文/别名补充。
- 关系：中文模板 + 谓词白名单；仅当主客体均在本节已抽取实体集合中时才保留（强过滤）。

并行：ThreadPoolExecutor 按「节」并行，默认较少 worker，避免 CPU/内存尖峰与 I/O 争用。

为何 rule 模式极快结束：
- 每节只做内存中的 str.find / 正则，无网络、几乎无磁盘 I/O；单节通常数百～数千字符，计算量极小。
- 2658 节在单机上可在 1 秒内跑完，tqdm 显示的 it/s 会极高，属正常现象。
- 接入 DeepSeek（--mode llm 或 hybrid）后主要耗时在网络请求与模型推理，速度会显著下降。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from collections import defaultdict
from typing import Any, Dict, List, Set, Tuple

try:
    from tqdm import tqdm
except ImportError:
    tqdm = None  # type: ignore

from relation_kg14 import KG14_RELATION_ORDER

# --- 参考标注路径（构建实体词典） ---
DEFAULT_REFERENCE = Path(__file__).resolve().parent / "experimentData" / "annotations.json"

# 补充：常见英文/教材混排词 -> 与参考类型一致
EXTRA_LEXICON: List[Tuple[str, str]] = [
    ("link list", "线性结构"),
    ("Linked List", "线性结构"),
    ("Binary Tree", "树形结构"),
    ("binary tree", "树形结构"),
    ("Graph", "图结构"),
    ("graph", "图结构"),
    ("Queue", "线性结构"),
    ("queue", "线性结构"),
    ("Stack", "线性结构"),
    ("stack", "线性结构"),
    ("Heap", "树形结构"),
    ("hash table", "数据结构"),
    ("Hash Table", "数据结构"),
    ("DFS", "遍历算法"),
    ("BFS", "遍历算法"),
    ("KMP", "算法"),
    ("Dijkstra", "算法"),
    ("Prim", "算法"),
    ("Kruskal", "算法"),
    ("AVL", "树形结构"),
    ("BST", "树形结构"),
]

# 关系模板：(正则, 谓词, 是否交换主客体) — 谓词为 KG14（与训练 relation_mapping 一致）
RELATION_PATTERNS: List[Tuple[str, str, bool]] = [
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})是([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})的一种", "is-a", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})属于([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "is-a", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})包含([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "contains", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})由([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})组成", "contains", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})使用([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "used-in", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})采用([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "used-in", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})基于([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "based-on", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})依赖([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "depends-on", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})实现([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "used-in", True),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})又称为([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "analogous-to", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})又称([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "analogous-to", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})也叫([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "analogous-to", False),
    (r"([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})等同于([\u4e00-\u9fffA-Za-z0-9·（）\[\]_]{2,24})", "analogous-to", False),
]


def load_reference_lexicon(
    reference_path: Path,
) -> Tuple[List[Tuple[str, str]], Set[str], List[Tuple[str, str, str]], Set[str]]:
    """从参考 annotations 构建有序词典、谓词白名单、参考三元组列表、实体类型集合。"""
    with open(reference_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    pairs: List[Tuple[str, str]] = []
    seen_text: Dict[str, str] = {}
    for _fn, block in data.get("annotations", {}).items():
        for ent in block.get("entities", []):
            t, typ = ent.get("text", "").strip(), ent.get("type", "").strip()
            if len(t) < 2:
                continue
            if t not in seen_text:
                seen_text[t] = typ
                pairs.append((t, typ))
    predicates: Set[str] = set()
    ref_triples: List[Tuple[str, str, str]] = []
    seen_triple: Set[Tuple[str, str, str]] = set()
    for _fn, block in data.get("annotations", {}).items():
        for rel in block.get("relations", []):
            p = rel.get("predicate")
            s = (rel.get("subject") or "").strip()
            o = (rel.get("object") or "").strip()
            if p and s and o:
                predicates.add(p)
                key = (s, p, o)
                if key not in seen_triple:
                    seen_triple.add(key)
                    ref_triples.append((s, p, o))
    for _, pred, _ in RELATION_PATTERNS:
        predicates.add(pred)
    predicates.update(KG14_RELATION_ORDER)
    pairs.extend(EXTRA_LEXICON)
    pairs.sort(key=lambda x: len(x[0]), reverse=True)
    entity_types: Set[str] = set()
    for _w, typ in pairs:
        if typ:
            entity_types.add(typ)
    return pairs, predicates, ref_triples, entity_types


def split_by_section_headers(text: str) -> List[Tuple[str, str]]:
    """按 `## 标题`（非 ###）切分；返回 (section_key, body)。"""
    sections: List[Tuple[str, str]] = []
    current_title = "preamble"
    lines_buf: List[str] = []
    for line in text.splitlines():
        if line.startswith("## ") and not line.startswith("###"):
            body = "\n".join(lines_buf)
            if body.strip():
                sections.append((current_title, body))
            current_title = line[3:].strip()
            lines_buf = []
        else:
            lines_buf.append(line)
    tail = "\n".join(lines_buf)
    if tail.strip():
        sections.append((current_title, tail))
    return sections


def _normalize_span(s: str) -> str:
    return s.strip().strip("，。；、,.;:")


def extract_entities_nonoverlap(
    text: str,
    lexicon: List[Tuple[str, str]],
    max_entities: int = 256,
) -> List[Dict[str, str]]:
    """词长降序非重叠匹配；同一 text 只保留首次类型。"""
    n = len(text)
    covered = [False] * n
    found: List[Dict[str, str]] = []
    used_text: Set[str] = set()

    for word, typ in lexicon:
        if len(found) >= max_entities:
            break
        if word in used_text:
            continue
        start = 0
        wl = len(word)
        if wl < 2:
            continue
        while True:
            if word in used_text:
                break
            pos = text.find(word, start)
            if pos == -1:
                break
            end = pos + wl
            if not any(covered[pos:end]):
                for i in range(pos, end):
                    covered[i] = True
                found.append({"text": word, "type": typ})
                used_text.add(word)
                if len(found) >= max_entities:
                    break
            start = pos + 1
    return found


def enrich_relations_from_reference(
    entity_texts: Set[str],
    ref_triples: List[Tuple[str, str, str]],
    max_relations: int = 120,
) -> List[Dict[str, str]]:
    """参考三元组在本节实体集合中共现时回放，精度依赖参考集质量。"""
    out: List[Dict[str, str]] = []
    seen: Set[Tuple[str, str, str]] = set()
    for s, p, o in ref_triples:
        if len(out) >= max_relations:
            break
        if s in entity_texts and o in entity_texts:
            key = (s, p, o)
            if key in seen:
                continue
            seen.add(key)
            out.append({"subject": s, "predicate": p, "object": o})
    return out


def extract_relations_filtered(
    text: str,
    entity_texts: Set[str],
    predicate_whitelist: Set[str],
) -> List[Dict[str, str]]:
    rels: List[Dict[str, str]] = []
    seen: Set[Tuple[str, str, str]] = set()

    for pattern, pred, swap in RELATION_PATTERNS:
        if pred not in predicate_whitelist:
            continue
        try:
            for m in re.finditer(pattern, text):
                a, b = m.group(1), m.group(2)
                a, b = _normalize_span(a), _normalize_span(b)
                if len(a) < 2 or len(b) < 2 or a == b:
                    continue
                subj, obj = (b, a) if swap else (a, b)
                if subj not in entity_texts or obj not in entity_texts:
                    continue
                key = (subj, pred, obj)
                if key in seen:
                    continue
                seen.add(key)
                rels.append({"subject": subj, "predicate": pred, "object": obj})
        except re.error:
            continue
    return rels


def annotate_section(
    section_text: str,
    lexicon: List[Tuple[str, str]],
    predicate_whitelist: Set[str],
    ref_triples: List[Tuple[str, str, str]],
    min_chars: int,
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    if len(section_text.strip()) < min_chars:
        return [], []
    entities = extract_entities_nonoverlap(section_text, lexicon)
    etexts = {e["text"] for e in entities}
    relations_rule = extract_relations_filtered(section_text, etexts, predicate_whitelist)
    relations_ref = enrich_relations_from_reference(etexts, ref_triples)
    # 合并去重，规则优先（先写规则再补充参考）
    seen_k: Set[Tuple[str, str, str]] = set()
    merged: List[Dict[str, str]] = []
    for r in relations_rule + relations_ref:
        k = (r["subject"], r["predicate"], r["object"])
        if k in seen_k:
            continue
        seen_k.add(k)
        merged.append(r)
    return entities, merged


def _merge_entity_lists(
    a: List[Dict[str, str]], b: List[Dict[str, str]]
) -> List[Dict[str, str]]:
    seen: Set[Tuple[str, str]] = set()
    out: List[Dict[str, str]] = []
    for e in a + b:
        k = (e["text"], e["type"])
        if k not in seen:
            seen.add(k)
            out.append(e)
    return out


def _merge_relation_lists(
    a: List[Dict[str, str]], b: List[Dict[str, str]]
) -> List[Dict[str, str]]:
    seen: Set[Tuple[str, str, str]] = set()
    out: List[Dict[str, str]] = []
    for r in a + b:
        k = (r["subject"], r["predicate"], r["object"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def process_one_section(
    args: Tuple[Any, ...],
) -> Tuple[str, Dict[str, Any]]:
    """task: (file_key, section_title, body, cfg_dict)"""
    file_key, section_title, body, cfg = args
    min_chars = cfg["min_chars"]
    ann_key = f"{file_key}::{section_title}"

    if len(body.strip()) < min_chars:
        return ann_key, {"entities": [], "relations": [], "_chars": len(body), "_skip": True}

    lexicon = cfg["lexicon"]
    pred_whitelist = cfg["predicate_whitelist"]
    ref_triples = cfg["ref_triples"]
    mode = cfg["mode"]

    if mode == "rule":
        ents, rels = annotate_section(body, lexicon, pred_whitelist, ref_triples, min_chars)
        return ann_key, {"entities": ents, "relations": rels, "_chars": len(body)}

    from deepseek_annotate_client import annotate_section_with_deepseek, filter_by_whitelist

    entity_types_list = sorted(cfg["entity_types_set"])
    predicates_list = sorted(pred_whitelist)
    llm_max_chars = cfg["llm_max_chars"]

    if mode == "llm":
        ents, rels, err = annotate_section_with_deepseek(
            body, entity_types_list, predicates_list, llm_max_chars
        )
        if err:
            ents, rels = [], []
        else:
            ents, rels = filter_by_whitelist(
                ents, rels, cfg["entity_types_set"], pred_whitelist
            )
        return ann_key, {
            "entities": ents,
            "relations": rels,
            "_chars": len(body),
            "_llm_error": err,
        }

    # hybrid: 规则 + DeepSeek，再合并；关系侧叠加参考三元组（基于合并后实体集合）
    ents_r, rels_r = annotate_section(body, lexicon, pred_whitelist, ref_triples, min_chars)
    ents_l, rels_l, err = annotate_section_with_deepseek(
        body, entity_types_list, predicates_list, llm_max_chars
    )
    if not err and (ents_l or rels_l):
        ents_l, rels_l = filter_by_whitelist(
            ents_l, rels_l, cfg["entity_types_set"], pred_whitelist
        )
    else:
        ents_l, rels_l = [], []

    ents = _merge_entity_lists(ents_r, ents_l)
    etexts = {e["text"] for e in ents}
    rels_ref_extra = enrich_relations_from_reference(etexts, ref_triples)
    rels = _merge_relation_lists(_merge_relation_lists(rels_r, rels_l), rels_ref_extra)

    return ann_key, {
        "entities": ents,
        "relations": rels,
        "_chars": len(body),
        "_llm_error": err,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="merged_deepseek TXT 批量实体-关系标注")
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "output" / "txt" / "merged_deepseek",
        help="合并 txt 所在目录",
    )
    parser.add_argument(
        "--reference",
        type=Path,
        default=DEFAULT_REFERENCE,
        help="参考 annotations.json（实体词典与谓词来源）",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="输出 JSON 路径，默认 input-dir/annotations_merged_deepseek.json",
    )
    parser.add_argument(
        "--mode",
        choices=("rule", "llm", "hybrid"),
        default="rule",
        help="rule=仅词典+规则（极快）；llm=仅 DeepSeek；hybrid=规则+DeepSeek 合并",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="线程数。LLM 模式下建议 2~4，避免 API 限流",
    )
    parser.add_argument("--min-section-chars", type=int, default=80, help="节最小字符数，过短跳过")
    parser.add_argument(
        "--llm-max-chars",
        type=int,
        default=6000,
        help="送入模型的单节最大字符数（超出截断）",
    )
    parser.add_argument(
        "--llm-max-sections",
        type=int,
        default=None,
        help="仅处理前 N 节（调试用，默认全部）",
    )
    args = parser.parse_args()

    input_dir = args.input_dir.resolve()
    if not input_dir.is_dir():
        print(f"目录不存在: {input_dir}", file=sys.stderr)
        sys.exit(1)
    out_path = args.output or (input_dir / "annotations_merged_deepseek.json")

    lexicon, predicate_whitelist, ref_triples, entity_types_set = load_reference_lexicon(
        args.reference
    )
    print(f"词典条目数（含补充）: {len(lexicon)}")
    print(f"谓词白名单数量: {len(predicate_whitelist)}")
    print(f"参考三元组数: {len(ref_triples)}")
    print(f"实体类型数: {len(entity_types_set)}")
    print(f"标注模式: {args.mode}")

    txt_files = sorted(
        p for p in input_dir.iterdir() if p.suffix.lower() == ".txt" and p.is_file()
    )
    if not txt_files:
        print(f"未找到 txt: {input_dir}", file=sys.stderr)
        sys.exit(1)

    cfg_base: Dict[str, Any] = {
        "lexicon": lexicon,
        "predicate_whitelist": predicate_whitelist,
        "ref_triples": ref_triples,
        "entity_types_set": entity_types_set,
        "min_chars": args.min_section_chars,
        "mode": args.mode,
        "llm_max_chars": args.llm_max_chars,
    }
    tasks: List[Tuple[str, str, str, Dict[str, Any]]] = []
    for fp in txt_files:
        text = fp.read_text(encoding="utf-8", errors="replace")
        sections = split_by_section_headers(text)
        fk = fp.name
        for sec_title, body in sections:
            tasks.append((fk, sec_title, body, cfg_base))

    if args.llm_max_sections is not None and args.llm_max_sections > 0:
        tasks = tasks[: args.llm_max_sections]
        print(f"调试限制: 仅处理前 {len(tasks)} 节")

    print(f"待处理节数: {len(tasks)}（来自 {len(txt_files)} 个文件），workers={args.workers}")
    if args.mode in ("llm", "hybrid"):
        print(
            "提示: LLM/hybrid 模式较慢；若节数很多请配合 --llm-max-sections 试跑。"
            " 过短节（不足 --min-section-chars）会跳过且不调用 API。"
        )

    annotations: Dict[str, Any] = {}
    total_ent = 0
    total_rel = 0

    def _keep_payload(payload: Dict[str, Any]) -> bool:
        if payload.get("_skip"):
            return False
        return bool(payload.get("entities")) or bool(payload.get("relations"))

    skipped_short = 0
    llm_errors = 0

    if args.workers <= 1:
        iterator = (
            process_one_section(t) for t in (tasks if tqdm is None else tqdm(tasks, desc="sections"))
        )
        for ann_key, payload in iterator:
            if payload.get("_skip"):
                skipped_short += 1
            if payload.get("_llm_error"):
                llm_errors += 1
            if not _keep_payload(payload):
                continue
            annotations[ann_key] = {"entities": payload["entities"], "relations": payload["relations"]}
            total_ent += len(payload["entities"])
            total_rel += len(payload["relations"])
    else:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futures = {ex.submit(process_one_section, t): t for t in tasks}
            pbar = tqdm(total=len(futures), desc="sections") if tqdm else None
            for fut in as_completed(futures):
                ann_key, payload = fut.result()
                if pbar:
                    pbar.update(1)
                if payload.get("_skip"):
                    skipped_short += 1
                if payload.get("_llm_error"):
                    llm_errors += 1
                if not _keep_payload(payload):
                    continue
                annotations[ann_key] = {"entities": payload["entities"], "relations": payload["relations"]}
                total_ent += len(payload["entities"])
                total_rel += len(payload["relations"])
            if pbar:
                pbar.close()

    out_obj = {
        "metadata": {
            "dataset_name": "merged_deepseek_auto",
            "description": "基于 experimentData/annotations 词典 + 规则/DeepSeek，对 merged_deepseek 按节标注",
            "source_dir": str(input_dir),
            "reference_annotations": str(args.reference.resolve()),
            "reference_triple_count": len(ref_triples),
            "mode": args.mode,
            "llm_max_chars": args.llm_max_chars,
            "llm_max_sections": args.llm_max_sections,
            "min_section_chars": args.min_section_chars,
            "workers": args.workers,
            "total_sections_with_content": len(annotations),
            "total_entities": total_ent,
            "total_relations": total_rel,
            "sections_skipped_short": skipped_short,
            "llm_section_errors": llm_errors,
        },
        "annotations": annotations,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out_obj, f, ensure_ascii=False, indent=2)
    print(f"已写入: {out_path}")
    print(f"节数（有实体或关系）: {len(annotations)}，实体总数: {total_ent}，关系总数: {total_rel}")

    # 按原 txt 文件名聚合（便于 entity_markers_bert 等按单文件路径读取）
    by_file: Dict[str, Dict[str, List[Any]]] = defaultdict(lambda: {"entities": [], "relations": []})
    ent_seen_by_file: Dict[str, Set[Tuple[str, str]]] = defaultdict(set)
    rel_seen_by_file: Dict[str, Set[Tuple[str, str, str]]] = defaultdict(set)
    for key, payload in annotations.items():
        if "::" not in key:
            continue
        fname = key.split("::", 1)[0]
        for e in payload.get("entities", []):
            ek = (e["text"], e["type"])
            if ek not in ent_seen_by_file[fname]:
                ent_seen_by_file[fname].add(ek)
                by_file[fname]["entities"].append(e)
        for r in payload.get("relations", []):
            rk = (r["subject"], r["predicate"], r["object"])
            if rk not in rel_seen_by_file[fname]:
                rel_seen_by_file[fname].add(rk)
                by_file[fname]["relations"].append(r)

    by_file_path = out_path.parent / f"{out_path.stem}_by_file.json"
    by_file_obj = {
        "metadata": {
            **out_obj["metadata"],
            "aggregation": "按 merged_deepseek 文件名合并各节，实体/关系去重",
            "source_sections_file": str(out_path.name),
        },
        "annotations": by_file,
    }
    with open(by_file_path, "w", encoding="utf-8") as f:
        json.dump(by_file_obj, f, ensure_ascii=False, indent=2)
    print(f"已写入（按文件聚合）: {by_file_path}")


if __name__ == "__main__":
    main()

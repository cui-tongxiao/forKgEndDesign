# -*- coding: utf-8 -*-
"""
教材合并 TXT 的 DeepSeek 批量标注：实体类型对齐 entity_vocab.json，关系类型对齐 KG14（relation_mapping.json）。

用法示例：
  python annotate_textbooks.py --txt-dir output/txt/merged_deepseek --output output/txt/merged_deepseek/annotations_merged_deepseek_by_file.json
  python annotate_textbooks.py --export-training --training-output-dir output/txt/merged_deepseek
  python annotate_textbooks.py --max-files 1 --dry-run   # 仅加载配置，不调 API
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # type: ignore

from deepseek_dev_config import DEEPSEEK_API_BASE, DEEPSEEK_API_KEY, DEEPSEEK_MODEL
from relation_kg14 import KG14_RELATION_ORDER, KG14_RELATION_TYPES, unify_predicate

# 项目根（EndDesign）
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON_PROJECT2 = Path(__file__).resolve().parent

DEFAULT_TXT_DIR = PYTHON_PROJECT2 / "output" / "txt" / "merged_deepseek"
DEFAULT_ENTITY_VOCAB = PROJECT_ROOT / "training_data" / "entity_vocab.json"
DEFAULT_RELATION_MAPPING = PROJECT_ROOT / "models" / "kg_relation_model" / "relation_mapping.json"
DEFAULT_OUTPUT = DEFAULT_TXT_DIR / "annotations_merged_deepseek_by_file.json"
LOG_FILE = PYTHON_PROJECT2 / "logs" / "annotate_textbooks.log"


def _setup_logging(log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
        force=True,
    )


logger = logging.getLogger(__name__)


def load_entity_types(vocab_path: Path) -> Tuple[Dict[str, int], List[str]]:
    """从 entity_vocab.json 加载实体类型（排除 <PAD>、<UNK> 等特殊键）。"""
    with open(vocab_path, "r", encoding="utf-8") as f:
        vocab = json.load(f)
    special = {"<PAD>", "<UNK>", "<pad>", "<unk>"}
    filtered = {k: v for k, v in vocab.items() if k and not k.startswith("<") and k not in special}
    # 保留 example-of 等合法键（若存在）
    types_ordered = sorted(filtered.keys(), key=lambda x: filtered[x])
    return filtered, types_ordered


def load_relation_types(mapping_path: Path) -> List[str]:
    with open(mapping_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return list(data.get("relation_types", KG14_RELATION_ORDER))


class TextChunker:
    """按字符窗口分段，带重叠。"""

    @staticmethod
    def chunk_text(text: str, chunk_size: int, overlap: int) -> List[Dict[str, Any]]:
        if chunk_size <= 0:
            return [{"text": text, "start": 0, "end": len(text)}]
        overlap = min(overlap, chunk_size - 1) if chunk_size > 1 else 0
        chunks: List[Dict[str, Any]] = []
        n = len(text)
        start = 0
        while start < n:
            end = min(start + chunk_size, n)
            chunks.append({"text": text[start:end], "start": start, "end": end})
            if end >= n:
                break
            start = max(end - overlap, start + 1)
        return chunks


class DeepSeekAnnotatorClient:
    """OpenAI 兼容接口调用 DeepSeek。"""

    def __init__(self, api_key: str, api_base: str, model: str):
        if OpenAI is None:
            raise RuntimeError("请安装: pip install openai")
        self.client = OpenAI(api_key=api_key, base_url=api_base.rstrip("/"))
        self.model = model

    def annotate(
        self,
        text: str,
        entity_type_lines: str,
        relation_type_lines: str,
        max_retries: int = 3,
        retry_delay: float = 3.0,
    ) -> Optional[Dict[str, Any]]:
        prompt = self._build_prompt(text, entity_type_lines, relation_type_lines)
        last_err: Optional[str] = None
        for attempt in range(max_retries + 1):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "你是教材知识抽取专家。只输出纯 JSON，不要 Markdown 代码块外的解释。实体 type 与关系 predicate 必须来自用户给定的封闭集合。",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.1,
                    max_tokens=4096,
                )
                raw = (response.choices[0].message.content or "").strip()
                result = self._parse_response_json(raw)
                if not isinstance(result, dict):
                    raise ValueError("根节点须为 JSON 对象")
                result.setdefault("entities", [])
                result.setdefault("relations", [])
                return result
            except Exception as e:
                last_err = str(e)
                logger.warning("API/解析失败 (尝试 %s/%s): %s", attempt + 1, max_retries + 1, last_err)
                if attempt < max_retries:
                    time.sleep(retry_delay)
        logger.error("标注失败，放弃本段: %s", last_err)
        return None

    @staticmethod
    def _parse_response_json(raw: str) -> Dict[str, Any]:
        """
        尽可能容错地解析模型返回 JSON：
        1) 去除 Markdown 围栏
        2) 直接 json.loads
        3) 失败时提取第一个平衡的 {...} 再解析
        """
        cleaned = raw.strip()
        cleaned = re.sub(r"^```json\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"^```\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            obj = json.loads(cleaned)
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass

        candidate = DeepSeekAnnotatorClient._extract_balanced_json_object(cleaned)
        if candidate is None:
            raise json.JSONDecodeError("No balanced JSON object found", cleaned, 0)
        obj = json.loads(candidate)
        if not isinstance(obj, dict):
            raise ValueError("JSON root is not object")
        return obj

    @staticmethod
    def _extract_balanced_json_object(text: str) -> Optional[str]:
        """从文本中提取第一个平衡花括号对象，忽略字符串内花括号。"""
        start = text.find("{")
        if start == -1:
            return None
        in_str = False
        esc = False
        depth = 0
        for i in range(start, len(text)):
            ch = text[i]
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if in_str:
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start : i + 1]
        return None

    def _build_prompt(self, text: str, entity_type_lines: str, relation_type_lines: str) -> str:
        return f"""请从下列教材文本中抽取实体与关系。

## 文本
```
{text}
```

## 实体类型（type 必须完全等于下列之一）
{entity_type_lines}

## 关系类型（predicate 必须完全等于下列之一）
{relation_type_lines}

## 输出 JSON 格式（仅此一个对象，无其它文字）
{{
  "entities": [
    {{
      "text": "原文中出现的完整实体字符串",
      "type": "实体类型",
      "start": 0,
      "end": 4
    }}
  ],
  "relations": [
    {{
      "subject": "主体实体文本（须与某实体 text 一致）",
      "predicate": "关系类型英文标识",
      "object": "客体实体文本（须与某实体 text 一致）"
    }}
  ]
}}

规则：
1. start/end 为全文**从 0 起**的字符下标，end 为开区间或闭区间请与原文切片一致；若无法精确定位可省略 start/end。
2. 每条 relation 的 subject/object 必须在 entities 中出现（字符串完全一致）。
3. 宁缺毋滥；无把握的关系不要输出。
4. 教材中常见：is-a、contains、depends-on、used-in、has-property、based-on、analogous-to、example-of、produces 等，但必须仅从上方关系列表选择。

现在开始，只输出 JSON：
"""


def _filter_entities(entities: List[Dict[str, Any]], allowed_types: Set[str]) -> List[Dict[str, Any]]:
    out = []
    for e in entities:
        if not isinstance(e, dict):
            continue
        t = (e.get("type") or "").strip()
        txt = (e.get("text") or "").strip()
        if len(txt) < 1 or t not in allowed_types:
            if t and t not in allowed_types:
                logger.debug("过滤实体（类型不在词表）: %s / %s", txt[:20], t)
            continue
        row: Dict[str, Any] = {"text": txt, "type": t}
        for k in ("start", "end", "source_file", "chunk_id", "entity_id"):
            if k in e:
                row[k] = e[k]
        out.append(row)
    return out


def _filter_relations(
    relations: List[Dict[str, Any]],
    entity_texts: Set[str],
    allowed_predicates: Set[str],
) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for r in relations:
        if not isinstance(r, dict):
            continue
        s = (r.get("subject") or "").strip()
        p = unify_predicate((r.get("predicate") or "").strip())
        o = (r.get("object") or "").strip()
        if len(s) < 1 or len(o) < 1:
            continue
        if p not in allowed_predicates:
            logger.debug("过滤关系（谓词无效）: %s", p)
            continue
        if s not in entity_texts or o not in entity_texts:
            logger.debug("过滤关系（端点不在实体集）: %s %s %s", s, p, o)
            continue
        item: Dict[str, str] = {"subject": s, "predicate": p, "object": o}
        if r.get("description"):
            item["description"] = str(r["description"])[:500]
        out.append(item)
    return out


def _dedupe_entities(entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen: Set[Tuple[str, str]] = set()
    out: List[Dict[str, Any]] = []
    for e in entities:
        k = (e.get("text", ""), e.get("type", ""))
        if k in seen:
            continue
        seen.add(k)
        out.append(e)
    return out


def _dedupe_relations(relations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen: Set[Tuple[str, str, str]] = set()
    out: List[Dict[str, Any]] = []
    for r in relations:
        k = (r.get("subject", ""), r.get("predicate", ""), r.get("object", ""))
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def annotate_one_file(
    path: Path,
    client: DeepSeekAnnotatorClient,
    allowed_entity_types: Set[str],
    allowed_predicates: Set[str],
    entity_type_lines: str,
    relation_type_lines: str,
    chunk_size: int,
    overlap: int,
    chunk_delay: float,
    max_retries: int,
) -> Optional[Dict[str, Any]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    fname = path.name
    if len(text) <= chunk_size:
        chunks = [{"text": text, "start": 0, "end": len(text)}]
    else:
        chunks = TextChunker.chunk_text(text, chunk_size, overlap)
    logger.info("%s: 分 %s 段", fname, len(chunks))

    all_entities: List[Dict[str, Any]] = []
    all_relations: List[Dict[str, Any]] = []
    eid = 0

    def process_chunk_recursive(
        chunk_text: str,
        chunk_start: int,
        chunk_end: int,
        chunk_tag: str,
        depth: int = 0,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], int]:
        """
        对单段做标注；失败时自动二分递归重试，提升覆盖率。
        返回 (entities, relations, failed_leaf_chunks)
        """
        res = client.annotate(
            chunk_text,
            entity_type_lines,
            relation_type_lines,
            max_retries=max_retries,
        )
        if res:
            ents: List[Dict[str, Any]] = []
            rels: List[Dict[str, Any]] = []
            for ent in res.get("entities", []):
                if not isinstance(ent, dict):
                    continue
                e = dict(ent)
                if "start" in e and isinstance(e["start"], int):
                    e["start"] = e["start"] + chunk_start
                if "end" in e and isinstance(e["end"], int):
                    e["end"] = e["end"] + chunk_start
                e["source_file"] = fname
                e["chunk_id"] = chunk_tag
                ents.append(e)
            for rel in res.get("relations", []):
                if isinstance(rel, dict):
                    r = dict(rel)
                    r["source_file"] = fname
                    r["chunk_id"] = chunk_tag
                    rels.append(r)
            return ents, rels, 0

        # 失败后尝试二分，直到达到最小段长或最大深度
        max_split_depth = 4
        min_split_chars = 900
        if depth >= max_split_depth or len(chunk_text) <= min_split_chars:
            logger.warning(
                "段最终失败并放弃: file=%s chunk=%s depth=%s chars=%s",
                fname,
                chunk_tag,
                depth,
                len(chunk_text),
            )
            return [], [], 1

        mid = len(chunk_text) // 2
        left_text = chunk_text[:mid]
        right_text = chunk_text[mid:]
        left_end = chunk_start + len(left_text)
        right_start = left_end
        logger.info(
            "段失败，自动二分重试: file=%s chunk=%s depth=%s chars=%s -> (%s,%s)",
            fname,
            chunk_tag,
            depth,
            len(chunk_text),
            len(left_text),
            len(right_text),
        )
        le, lr, lf = process_chunk_recursive(left_text, chunk_start, left_end, f"{chunk_tag}L", depth + 1)
        re_, rr, rf = process_chunk_recursive(right_text, right_start, chunk_end, f"{chunk_tag}R", depth + 1)
        return le + re_, lr + rr, lf + rf

    failed_leaf_chunks = 0
    for i, ch in enumerate(chunks):
        ents, rels, failed = process_chunk_recursive(
            ch["text"],
            ch["start"],
            ch["end"],
            str(i),
            depth=0,
        )
        for e in ents:
            e["entity_id"] = f"{fname}_{eid}"
            eid += 1
        all_entities.extend(ents)
        all_relations.extend(rels)
        failed_leaf_chunks += failed

        if chunk_delay > 0 and i < len(chunks) - 1:
            time.sleep(chunk_delay)

    all_entities = _filter_entities(all_entities, allowed_entity_types)
    all_entities = _dedupe_entities(all_entities)
    etexts = {e["text"] for e in all_entities}
    all_relations = _filter_relations(all_relations, etexts, allowed_predicates)
    all_relations = _dedupe_relations(all_relations)

    rel_stats: Dict[str, int] = defaultdict(int)
    for r in all_relations:
        rel_stats[r["predicate"]] += 1

    return {
        "entities": all_entities,
        "relations": all_relations,
        "file": fname,
        "annotated_at": datetime.now().isoformat(),
        "stats": {
            "entity_count": len(all_entities),
            "relation_count": len(all_relations),
            "relation_types": dict(rel_stats),
            "failed_leaf_chunks": failed_leaf_chunks,
            "initial_chunks": len(chunks),
        },
    }


def save_annotations(output_path: Path, annotations: Dict[str, Any], meta_extra: Dict[str, Any]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    total_e = sum(len(v.get("entities", [])) for v in annotations.values())
    total_r = sum(len(v.get("relations", [])) for v in annotations.values())
    total_failed_leaf_chunks = sum(v.get("stats", {}).get("failed_leaf_chunks", 0) for v in annotations.values())
    total_initial_chunks = sum(v.get("stats", {}).get("initial_chunks", 0) for v in annotations.values())
    data = {
        "metadata": {
            "version": "2.0",
            "created_at": datetime.now().isoformat(),
            "source": "DeepSeek API + annotate_textbooks.py",
            "model": DEEPSEEK_MODEL,
            "relation_schema": "kg14",
            "relation_types": KG14_RELATION_ORDER,
            "total_files": len(annotations),
            "total_entities": total_e,
            "total_relations": total_r,
            "total_initial_chunks": total_initial_chunks,
            "total_failed_leaf_chunks": total_failed_leaf_chunks,
            **meta_extra,
        },
        "annotations": annotations,
    }
    tmp = output_path.with_suffix(output_path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, output_path)
    logger.info("已保存: %s", output_path)


def export_training_format(annotations_path: Path, output_dir: Path) -> None:
    with open(annotations_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    ann = data.get("annotations", {})

    entity_samples: List[Dict[str, Any]] = []
    relation_samples: List[Dict[str, Any]] = []

    for filename, block in ann.items():
        for entity in block.get("entities", []):
            txt = entity.get("text", "")
            entity_samples.append(
                {
                    "text": txt,
                    "entity_text": txt,
                    "entity_type": entity.get("type", ""),
                    "start": entity.get("start", 0),
                    "end": entity.get("end", len(txt)),
                    "file": filename,
                    "entity_id": entity.get("entity_id", ""),
                }
            )
        for rel in block.get("relations", []):
            relation_samples.append(
                {
                    "subject": rel.get("subject", ""),
                    "predicate": rel.get("predicate", ""),
                    "object": rel.get("object", ""),
                    "source_file": filename,
                    "description": rel.get("description", ""),
                }
            )

    output_dir.mkdir(parents=True, exist_ok=True)
    entity_out = output_dir / "entity_train_new.json"
    relation_out = output_dir / "relation_train_new.json"
    stats_out = output_dir / "relation_statistics.json"

    with open(entity_out, "w", encoding="utf-8") as f:
        json.dump(entity_samples, f, ensure_ascii=False, indent=2)
    with open(relation_out, "w", encoding="utf-8") as f:
        json.dump(relation_samples, f, ensure_ascii=False, indent=2)

    dist: Dict[str, int] = defaultdict(int)
    for s in relation_samples:
        dist[s["predicate"]] += 1
    with open(stats_out, "w", encoding="utf-8") as f:
        json.dump(
            {"total_relations": len(relation_samples), "distribution": dict(dist)},
            f,
            ensure_ascii=False,
            indent=2,
        )

    logger.info("已写入: %s (%s 条)", entity_out, len(entity_samples))
    logger.info("已写入: %s (%s 条)", relation_out, len(relation_samples))
    logger.info("已写入: %s", stats_out)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="教材 TXT DeepSeek 标注（KG14 + entity_vocab）")
    p.add_argument("--txt-dir", type=Path, default=DEFAULT_TXT_DIR, help="合并 txt 目录")
    p.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="输出 annotations JSON")
    p.add_argument("--entity-vocab", type=Path, default=DEFAULT_ENTITY_VOCAB)
    p.add_argument("--relation-mapping", type=Path, default=DEFAULT_RELATION_MAPPING)
    p.add_argument("--max-workers", type=int, default=3)
    p.add_argument("--chunk-size", type=int, default=3500, help="每段最大字符数（模型上下文有限，不宜过大）")
    p.add_argument("--overlap", type=int, default=200)
    p.add_argument("--chunk-delay", type=float, default=0.4, help="段间休眠，降低限流")
    p.add_argument("--max-retries", type=int, default=3)
    p.add_argument("--max-files", type=int, default=None, help="仅处理前 N 个 txt（调试）")
    p.add_argument("--no-skip-existing", action="store_true", help="覆盖已有标注条目")
    p.add_argument(
        "--ensure-complete",
        action="store_true",
        help="完整标注模式：等价于覆盖已有标注（--no-skip-existing）并建议重跑全部文件",
    )
    p.add_argument("--dry-run", action="store_true", help="只加载配置，不调用 API")
    p.add_argument(
        "--export-training",
        action="store_true",
        help="仅根据已有 output 导出 entity_train_new.json / relation_train_new.json，不调用 API",
    )
    p.add_argument(
        "--also-export-training",
        action="store_true",
        help="本次标注结束后自动导出训练用 JSON",
    )
    p.add_argument("--training-output-dir", type=Path, default=None, help="训练导出目录，默认与 output 同目录")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if args.ensure_complete:
        args.no_skip_existing = True
    _setup_logging(LOG_FILE)

    entity_vocab, entity_type_order = load_entity_types(args.entity_vocab)
    allowed_entity_types = set(entity_vocab.keys())
    relation_list = load_relation_types(args.relation_mapping)
    allowed_predicates = set(relation_list)

    entity_type_lines = "\n".join(f"- {t}" for t in entity_type_order)
    relation_descriptions = {
        "is-a": "分类/继承",
        "based-on": "基于某理论或原理",
        "used-in": "用于某结构/场景",
        "depends-on": "依赖",
        "example-of": "实例",
        "contains": "包含/组成",
        "defined-in": "定义来源",
        "has-property": "属性",
        "proposed-by": "提出者",
        "invented-by": "发明者",
        "produces": "产出/生成",
        "output-of": "输出所自",
        "analogous-to": "类比/同义扩展",
        "not-used-in": "不适用场景",
    }
    relation_type_lines = "\n".join(
        f"- {r}: {relation_descriptions.get(r, '')}" for r in relation_list
    )

    logger.info("实体类型数: %s", len(allowed_entity_types))
    logger.info("关系类型数: %s", len(allowed_predicates))

    if args.export_training:
        ap = args.output
        if not ap.is_file():
            logger.error("未找到标注文件: %s", ap)
            sys.exit(1)
        out_dir = args.training_output_dir or ap.parent
        export_training_format(ap, out_dir)
        return

    txt_dir = args.txt_dir.resolve()
    if not txt_dir.is_dir():
        logger.error("目录不存在: %s", txt_dir)
        sys.exit(1)

    output_path = args.output.resolve()
    existing: Dict[str, Any] = {}
    if output_path.is_file():
        try:
            with open(output_path, "r", encoding="utf-8") as f:
                existing = json.load(f).get("annotations", {})
            logger.info("已加载已有标注: %s 个文件", len(existing))
        except Exception as e:
            logger.warning("读取已有输出失败，将全新写入: %s", e)

    txt_files = sorted(p for p in txt_dir.iterdir() if p.suffix.lower() == ".txt" and p.is_file())
    if args.max_files:
        txt_files = txt_files[: args.max_files]

    to_run = []
    for p in txt_files:
        if not args.no_skip_existing and p.name in existing:
            logger.info("跳过已存在: %s", p.name)
            continue
        to_run.append(p)

    logger.info("待标注文件: %s", len(to_run))

    if args.dry_run:
        logger.info("dry-run 结束")
        return

    if OpenAI is None:
        logger.error("缺少依赖，请执行: pip install openai")
        sys.exit(1)

    if not to_run:
        logger.info("无新文件需要标注")
        if existing:
            save_annotations(
                output_path,
                existing,
                {"entity_vocab_path": str(args.entity_vocab), "relation_mapping_path": str(args.relation_mapping)},
            )
        return

    client = DeepSeekAnnotatorClient(DEEPSEEK_API_KEY, DEEPSEEK_API_BASE, DEEPSEEK_MODEL)

    def _task(fp: Path) -> Tuple[str, Optional[Dict[str, Any]]]:
        try:
            ann = annotate_one_file(
                fp,
                client,
                allowed_entity_types,
                allowed_predicates,
                entity_type_lines,
                relation_type_lines,
                args.chunk_size,
                args.overlap,
                args.chunk_delay,
                args.max_retries,
            )
            return fp.name, ann
        except Exception as e:
            logger.exception("标注异常 %s: %s", fp.name, e)
            return fp.name, None

    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futures = {ex.submit(_task, fp): fp for fp in to_run}
        for fut in as_completed(futures):
            name, ann = fut.result()
            if ann:
                existing[name] = ann
                logger.info("完成: %s | 实体 %s | 关系 %s", name, ann["stats"]["entity_count"], ann["stats"]["relation_count"])
            save_annotations(
                output_path,
                existing,
                {
                    "entity_vocab_path": str(args.entity_vocab.resolve()),
                    "relation_mapping_path": str(args.relation_mapping.resolve()),
                    "txt_dir": str(txt_dir),
                },
            )

    total_e = sum(len(v.get("entities", [])) for v in existing.values())
    total_r = sum(len(v.get("relations", [])) for v in existing.values())
    logger.info("全部完成: 文件 %s, 实体 %s, 关系 %s", len(existing), total_e, total_r)

    if args.also_export_training:
        out_dir = args.training_output_dir or output_path.parent
        export_training_format(output_path, out_dir)


if __name__ == "__main__":
    main()

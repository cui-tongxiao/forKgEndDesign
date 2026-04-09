# -*- coding: utf-8 -*-
"""
与 models/kg_relation_model/relation_mapping.json 一致的 14 类关系。
旧标注中的谓词统一映射到下列集合之一。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

_MAPPING_PATH = Path(__file__).resolve().parent.parent / "models" / "kg_relation_model" / "relation_mapping.json"


def _load_kg14_types() -> Tuple[frozenset, List[str]]:
    with open(_MAPPING_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    types = data["relation_types"]
    return frozenset(types), list(types)


KG14_RELATION_TYPES, KG14_RELATION_ORDER = _load_kg14_types()

# 旧谓词 -> KG14（与训练 relation_mapping 一致）
LEGACY_TO_KG14: Dict[str, str] = {
    "is-a": "is-a",
    "contains": "contains",
    "synonym": "analogous-to",
    "has-property": "has-property",
    "implemented-by": "used-in",
    "uses": "used-in",
    "refines-to": "is-a",
    "prerequisite-for": "depends-on",
    "supports": "has-property",
    "alternative-to": "analogous-to",
    "improves": "produces",
    "applied-in": "used-in",
    "depends-on": "depends-on",
    "optimizes": "produces",
    "time-complexity-compare": "analogous-to",
    "derived-from": "based-on",
    "based-on": "based-on",
    "solves": "produces",
    "applicable-to": "example-of",
    "space-complexity-compare": "analogous-to",
    "abstracts-to": "example-of",
    "stability-compare": "analogous-to",
}


def unify_predicate(predicate: str) -> str:
    p = (predicate or "").strip()
    if p in KG14_RELATION_TYPES:
        return p
    return LEGACY_TO_KG14.get(p, "analogous-to")


def unify_relation(
    rel: Dict[str, str],
) -> Dict[str, str]:
    out = dict(rel)
    out["predicate"] = unify_predicate(rel.get("predicate", ""))
    return out


def dedupe_relations(relations: List[Dict[str, str]]) -> List[Dict[str, str]]:
    seen: Set[Tuple[str, str, str]] = set()
    out: List[Dict[str, str]] = []
    for r in relations:
        u = unify_relation(r)
        k = (u["subject"], u["predicate"], u["object"])
        if k not in seen:
            seen.add(k)
            out.append(u)
    return out


def unify_annotations_json(data: Dict[str, Any]) -> Dict[str, Any]:
    """对 annotations 结构原地式转换 relations[].predicate。"""
    out = dict(data)
    annotations = out.get("annotations", {})
    new_ann: Dict[str, Any] = {}
    for fname, block in annotations.items():
        nb = dict(block)
        rels = nb.get("relations", [])
        nb["relations"] = dedupe_relations(rels)
        new_ann[fname] = nb
    out["annotations"] = new_ann
    meta = dict(out.get("metadata", {}))
    meta["relation_types"] = len(KG14_RELATION_ORDER)
    meta["relation_schema"] = "kg14"
    meta["relation_type_list"] = KG14_RELATION_ORDER
    out["metadata"] = meta
    return out


def migrate_annotations_file(path: Path) -> None:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    new_data = unify_annotations_json(data)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(new_data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description="将标注 JSON 中的关系谓词统一为 KG14")
    p.add_argument(
        "json_path",
        type=Path,
        nargs="?",
        default=Path(__file__).resolve().parent / "experimentData" / "annotations.json",
    )
    args = p.parse_args()
    migrate_annotations_file(args.json_path)
    print(f"已统一为 KG14: {args.json_path}")

# -*- coding: utf-8 -*-
"""DeepSeek Chat Completions（OpenAI 兼容）调用，用于按节 JSON 标注。"""
from __future__ import annotations

import json
import re
import ssl
import urllib.error
import urllib.request
from typing import Dict, List, Optional, Set, Tuple

from deepseek_dev_config import DEEPSEEK_API_BASE, DEEPSEEK_API_KEY, DEEPSEEK_MODEL


def _strip_code_fences(raw: str) -> str:
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```\w*\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    return s.strip()


def deepseek_chat_completion(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.2,
    timeout: int = 120,
) -> str:
    url = f"{DEEPSEEK_API_BASE.rstrip('/')}/chat/completions"
    body = json.dumps(
        {
            "model": DEEPSEEK_MODEL,
            "messages": messages,
            "temperature": temperature,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        },
        method="POST",
    )
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def parse_llm_annotation_json(raw: str) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """解析模型返回的 JSON，得到 entities / relations。"""
    cleaned = _strip_code_fences(raw)
    obj = json.loads(cleaned)
    if not isinstance(obj, dict):
        return [], []
    entities = obj.get("entities") or []
    relations = obj.get("relations") or []
    out_e: List[Dict[str, str]] = []
    out_r: List[Dict[str, str]] = []
    for e in entities:
        if not isinstance(e, dict):
            continue
        t, typ = (e.get("text") or "").strip(), (e.get("type") or "").strip()
        if len(t) >= 2 and len(typ) >= 2:
            out_e.append({"text": t, "type": typ})
    for r in relations:
        if not isinstance(r, dict):
            continue
        s = (r.get("subject") or "").strip()
        p = (r.get("predicate") or "").strip()
        o = (r.get("object") or "").strip()
        if len(s) >= 2 and len(p) >= 2 and len(o) >= 2:
            out_r.append({"subject": s, "predicate": p, "object": o})
    return out_e, out_r


def build_annotation_prompt(
    section_text: str,
    entity_types: List[str],
    predicates: List[str],
    max_chars: int,
) -> str:
    body = section_text if len(section_text) <= max_chars else section_text[:max_chars] + "\n\n[... 下文已截断 ...]"
    types_str = "、".join(sorted(entity_types))
    pred_str = "、".join(sorted(predicates))
    return f"""你是数据结构教材知识图谱标注助手。请阅读下列文本节选，抽取实体与关系。

【实体类型】必须从以下集合中选择（严格一致，不得自造类型）：
{types_str}

【关系谓词】必须从以下集合中选择（严格一致，不得自造谓词）：
{pred_str}

【输出要求】
仅输出一个 JSON 对象，不要 Markdown 代码块以外的文字。格式如下：
{{"entities":[{{"text":"术语","type":"类型"}}],"relations":[{{"subject":"主语","predicate":"谓词","object":"宾语"}}]}}
实体与关系应来自该节选内容，宁缺毋滥；若某类无内容则对应数组为空。

【文本节选】
{body}
"""


def annotate_section_with_deepseek(
    section_text: str,
    entity_types: List[str],
    predicates: List[str],
    max_chars: int,
    retries: int = 2,
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]], Optional[str]]:
    """
    调用 DeepSeek 返回本节的 entities / relations。
    若失败返回 ( [], [], error_message )。
    """
    prompt = build_annotation_prompt(section_text, entity_types, predicates, max_chars)
    messages = [
        {
            "role": "system",
            "content": "你只输出合法 JSON，不要输出解释性文字。",
        },
        {"role": "user", "content": prompt},
    ]
    last_err: Optional[str] = None
    for attempt in range(retries + 1):
        try:
            raw = deepseek_chat_completion(messages, temperature=0.15)
            ents, rels = parse_llm_annotation_json(raw)
            return ents, rels, None
        except (urllib.error.HTTPError, urllib.error.URLError, json.JSONDecodeError, KeyError) as e:
            last_err = str(e)
            continue
    return [], [], last_err


def filter_by_whitelist(
    entities: List[Dict[str, str]],
    relations: List[Dict[str, str]],
    allowed_types: Set[str],
    allowed_predicates: Set[str],
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """丢弃不在白名单内的类型或谓词。"""
    fe = [e for e in entities if e.get("type") in allowed_types]
    etexts = {e["text"] for e in fe}
    fr = []
    for r in relations:
        if r.get("predicate") not in allowed_predicates:
            continue
        if r["subject"] not in etexts or r["object"] not in etexts:
            continue
        fr.append(r)
    return fe, fr

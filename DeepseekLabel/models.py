# models.py
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
import time
import hashlib
from config import RELATION_TYPES

@dataclass
class Entity:
    """实体模型"""
    text: str
    type: str
    start: int = 0
    end: int = 0
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self):
        return {
            'text': self.text,
            'type': self.type,
            'start': self.start,
            'end': self.end,
            'confidence': self.confidence
        }

@dataclass
class Relation:
    """关系模型"""
    subject: str
    predicate: str
    object: str
    subject_entity: Optional[str] = None
    object_entity: Optional[str] = None
    confidence: float = 1.0
    category: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        # 自动设置关系类别
        rel_info = RELATION_TYPES.get(self.predicate, {})
        self.category = rel_info.get("category", 0)
        if not self.subject_entity:
            self.subject_entity = self.subject
        if not self.object_entity:
            self.object_entity = self.object
    
    def to_dict(self):
        return {
            'subject': self.subject,
            'predicate': self.predicate,
            'object': self.object,
            'subject_entity': self.subject_entity,
            'object_entity': self.object_entity,
            'confidence': self.confidence,
            'category': self.category
        }

@dataclass
class Annotation:
    """标注结果模型"""
    file_name: str
    text: str
    entities: List[Entity] = field(default_factory=list)
    relations: List[Relation] = field(default_factory=list)
    timestamp: str = ""
    file_hash: str = ""
    version: str = "3.0"
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        if not self.file_hash and self.text:
            self.file_hash = hashlib.md5(self.text.encode()).hexdigest()
    
    def to_dict(self):
        return {
            'file_name': self.file_name,
            'text': self.text[:500] + "..." if len(self.text) > 500 else self.text,
            'entities': [e.to_dict() for e in self.entities],
            'relations': [r.to_dict() for r in self.relations],
            'timestamp': self.timestamp,
            'file_hash': self.file_hash,
            'version': self.version,
            'metadata': self.metadata
        }
    
    @property
    def entity_count(self):
        return len(self.entities)
    
    @property
    def relation_count(self):
        return len(self.relations)
    
    @property
    def entity_types(self):
        return list(set(e.type for e in self.entities))
    
    @property
    def relation_types(self):
        return list(set(r.predicate for r in self.relations))

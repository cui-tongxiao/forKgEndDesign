# Neo4j图数据库配置指南

## 一、安装Neo4j

### Windows安装
1. 下载Neo4j Desktop: https://neo4j.com/download/
2. 安装并启动Neo4j Desktop
3. 创建新数据库项目
4. 启动数据库（默认端口7687）

### Docker安装（推荐）
```bash
docker run \
    --name neo4j \
    -p7474:7474 -p7687:7687 \
    -e NEO4J_AUTH=neo4j/password \
    -d neo4j:latest
```

## 二、配置连接

### 方式1：环境变量
```bash
# Windows PowerShell
$env:NEO4J_URI="bolt://localhost:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="your_password"

# Linux/Mac
export NEO4J_URI="bolt://localhost:7687"
export NEO4J_USER="neo4j"
export NEO4J_PASSWORD="your_password"
```

### 方式2：修改脚本
在 `08_advanced_ner_re.py` 中修改：
```python
NEO4J_URI = 'bolt://localhost:7687'
NEO4J_USER = 'neo4j'
NEO4J_PASSWORD = 'your_password'
```

## 三、安装Python依赖

```bash
pip install -r requirements.txt
```

### 安装spaCy英文模型（可选）
```bash
python -m spacy download en_core_web_sm
```

### 下载NLTK数据（首次运行自动下载）
脚本会自动下载必要的NLTK数据，或手动下载：
```python
import nltk
nltk.download('punkt')
nltk.download('averaged_perceptron_tagger')
```

## 四、运行脚本

```bash
cd pythonProject2
python 08_advanced_ner_re.py
```

## 五、查看结果

### 1. Neo4j Browser
访问 http://localhost:7474
- 用户名：neo4j
- 密码：你设置的密码

### 2. 常用查询

#### 查看所有实体
```cypher
MATCH (n:Entity) RETURN n LIMIT 100
```

#### 查看特定类型的实体
```cypher
MATCH (n:Entity {type: '线性结构'}) RETURN n
```

#### 查看关系
```cypher
MATCH (a:Entity)-[r]->(b:Entity) 
RETURN a, r, b LIMIT 50
```

#### 查看特定关系
```cypher
MATCH (a:Entity)-[r:IS_A]->(b:Entity) 
RETURN a, r, b LIMIT 20
```

#### 统计实体类型
```cypher
MATCH (n:Entity)
RETURN n.type, count(n) as count
ORDER BY count DESC
```

#### 统计关系类型
```cypher
MATCH ()-[r]->()
RETURN type(r), count(r) as count
ORDER BY count DESC
```

## 六、数据导出

### 导出为JSON
脚本会自动保存到 `output/json/kg_advanced.json`

### 从Neo4j导出
```cypher
// 导出所有节点和关系
MATCH (n:Entity)-[r]->(m:Entity)
RETURN n, r, m
```

## 七、常见问题

### 1. 连接失败
- 检查Neo4j是否启动
- 检查端口是否正确（默认7687）
- 检查用户名密码是否正确

### 2. 内存不足
- 增加Neo4j堆内存：修改 `neo4j.conf` 中的 `dbms.memory.heap.initial_size` 和 `dbms.memory.heap.max_size`

### 3. 性能优化
- 为常用属性创建索引：
```cypher
CREATE INDEX entity_text_index FOR (n:Entity) ON (n.text)
CREATE INDEX entity_type_index FOR (n:Entity) ON (n.type)
```

## 八、数据清理

### 删除所有数据
```cypher
MATCH (n) DETACH DELETE n
```

### 删除特定类型的实体
```cypher
MATCH (n:Entity {type: '算法类'}) DETACH DELETE n
```

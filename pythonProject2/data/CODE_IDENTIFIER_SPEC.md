# 代码-实体关联标识规范

## 1. 标识命名规范

### 1.1 关联ID格式
使用【关联ID：{类型}-{名称}-{变体}】格式，其中：
- `类型`：标识代码的类型（Algo、ADT、Syntax等）
- `名称`：主要标识名称（算法名、数据类型名等）
- `变体`：可选，表示变体或版本（如-Partition、-Dup2等）

### 1.2 代码注释格式
使用 `/* 对应{关联ID}的{描述} */` 或 `// 对应 {关联ID}：{描述}` 格式

## 2. 标识类型分类

### 2.1 算法类 (Algo-*)
- **格式**：`Algo-{算法名}-{操作/变体}`
- **示例**：
  - `Algo-QuickSort` - 快速排序主算法
  - `Algo-QuickSort-Partition` - 快速排序的划分操作
  - `Algo-QuickSort-QSort` - 快速排序的递归主体

### 2.2 抽象数据类型类 (ADT-*)
- **格式**：`ADT-{类型名}`
- **示例**：
  - `ADT-Complex` - 复数抽象数据类型
  - `ADT-List` - 线性表抽象数据类型

### 2.3 语法规则类 (Syntax-*)
- **格式**：`Syntax-{规则名}`
- **示例**：
  - `Syntax-Predefine` - 预定义常量及类型
  - `Syntax-Function` - 函数定义格式

### 2.4 算法分析类 (Algo-Analysis-*)
- **格式**：`Algo-Analysis-{序号}`
- **示例**：
  - `Algo-Analysis-1` - 算法分析示例1

## 3. 代码块标识方式

### 3.1 关联ID标记
在代码块前使用【关联ID：XXX】标记：
```
【关联ID：Algo-QuickSort】
/* 对应Algo-QuickSort的一趟划分操作 */
int Partition(SqList &L, int low, int high) {
    ...
}
```

### 3.2 注释关联
在代码注释中明确关联：
```
/* 对应Algo-QuickSort的递归排序主体 */
void QSort(SqList &L, int low, int high) {
    ...
}
```

### 3.3 行内注释
使用行内注释关联：
```
// 对应 Algo-MatrixMultiply：实现 n 阶矩阵乘积运算
for(i = 1; i <= n; i++) {
    ...
}
```

## 4. 实体关联规则

### 4.1 直接关联
- 关联ID直接对应实体名称（如 `Algo-QuickSort` → `快速排序`）
- 通过 `code_entity_mapping.txt` 文件建立映射关系

### 4.2 间接关联
- 通过函数名关联（如 `QuickSort` 函数 → `快速排序` 实体）
- 通过算法描述文本中的关键词关联

### 4.3 上下文关联
- 代码块前后500字符范围内的实体自动关联
- 同一段落或章节中的实体优先关联

## 5. 映射文件格式

`code_entity_mapping.txt` 文件格式：
```
关联ID | 实体名称 | 实体类型 | 代码类型 | 描述
```

示例：
```
Algo-QuickSort | 快速排序 | 高级算法 | algo_implementation | 快速排序算法实现
Algo-QuickSort-Partition | 划分操作 | 高级算法 | function | 快速排序的一趟划分操作
```

## 6. 使用建议

1. **统一命名**：同一算法的不同部分使用统一的关联ID前缀
2. **明确描述**：在注释中明确说明代码的功能和关联关系
3. **及时更新**：新增代码时及时更新映射文件
4. **保持一致性**：确保关联ID在文本中的使用保持一致

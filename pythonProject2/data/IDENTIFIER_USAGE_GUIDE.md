# 代码标识使用指南

## 快速开始

### 1. 基本格式

在代码块前添加关联ID标记：
```
【关联ID：Algo-QuickSort】
/* 对应Algo-QuickSort的一趟划分操作 */
int Partition(SqList &L, int low, int high) {
    ...
}
```

### 2. 注释格式

支持以下注释格式：

#### 格式1：块注释
```
/* 对应Algo-QuickSort的递归排序主体 */
void QSort(SqList &L, int low, int high) {
    ...
}
```

#### 格式2：行注释（中文冒号）
```
// 对应 Algo-MatrixMultiply：实现 n 阶矩阵乘积运算
for(i = 1; i <= n; i++) {
    ...
}
```

#### 格式3：行注释（英文冒号）
```
// 对应 Algo-MatrixMultiply: implement n*n matrix multiplication
for(i = 1; i <= n; i++) {
    ...
}
```

### 3. 标识命名规则

#### 算法标识
- 主算法：`Algo-{算法名}`
  - 示例：`Algo-QuickSort`、`Algo-HeapSort`
  
- 子操作：`Algo-{算法名}-{操作名}`
  - 示例：`Algo-QuickSort-Partition`、`Algo-HeapSort-HeapAdjust`

#### 抽象数据类型标识
- 格式：`ADT-{类型名}`
  - 示例：`ADT-Complex`、`ADT-List`

#### 语法规则标识
- 格式：`Syntax-{规则名}`
  - 示例：`Syntax-Predefine`、`Syntax-Function`

### 4. 映射文件更新

当添加新的代码标识时，需要在 `code_entity_mapping.txt` 中添加映射：

```
关联ID | 实体名称 | 实体类型 | 代码类型 | 描述
Algo-NewAlgorithm | 新算法 | 高级算法 | algo_implementation | 新算法实现
```

### 5. 最佳实践

1. **统一前缀**：同一算法的不同部分使用统一前缀
   ```
   【关联ID：Algo-QuickSort】
   【关联ID：Algo-QuickSort-Partition】
   【关联ID：Algo-QuickSort-QSort】
   ```

2. **明确描述**：在注释中提供清晰的描述
   ```
   /* 对应Algo-QuickSort的一趟划分操作：将序列分为两部分 */
   ```

3. **及时更新**：新增代码时同步更新映射文件

4. **保持一致性**：确保同一算法在不同位置的标识一致

### 6. 示例

#### 完整示例1：快速排序
```
【关联ID：Algo-QuickSort】
/* 对应Algo-QuickSort的一趟划分操作 */
int Partition(SqList &L, int low, int high) {
    L.r[0]=L.r[low];
    pivotkey=L.r[low].key;
    while(low<high) {
        while(low<high&&L.r[high].key>=pivotkey) --high;
        L.r[low]=L.r[high];
        while(low<high&&L.r[low].key<=pivotkey) ++low;
        L.r[high]=L.r[low];
    }
    L.r[low]=L.r[0];
    return low;
}

/* 对应Algo-QuickSort的递归排序主体 */
void QSort(SqList &L,int low,int high) {
    if(low<high){
        pivotloc=Partition(L, low, high);
        QSort(L, low, pivotloc-1);
        QSort(L, pivotloc+1, high);
    }
}

/* 对应Algo-QuickSort的对外接口 */
void QuickSort(SqList &L) {
    QSort(L,1,L.length);
}
```

#### 完整示例2：抽象数据类型
```
【关联ID：ADT-Complex】
// 对应 ADT-Complex：用结构体实现复数的存储
typedef struct {
    float Realpart;
    float Imagepart;
} Complex;

// 对应 ADT-Complex：实现复数的Create操作
void Create(Complex &C, float x, float y) {
    C.Realpart = x;
    C.Imagepart = y;
}
```

### 7. 常见问题

**Q: 如果代码块没有关联ID怎么办？**
A: 系统会自动识别函数定义，并尝试通过函数名匹配实体。但建议添加关联ID以获得更准确的关联。

**Q: 如何关联多个实体？**
A: 一个代码块可以关联多个实体，系统会自动识别代码前后500字符范围内的所有相关实体。

**Q: 标识名称可以自定义吗？**
A: 可以，但建议遵循命名规范，并在映射文件中添加对应的实体映射关系。

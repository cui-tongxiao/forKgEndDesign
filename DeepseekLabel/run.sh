#!/bin/bash
echo "========================================"
echo "数据结构知识图谱标注工具"
echo "========================================"
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到Python，请安装Python 3.8+"
    exit 1
fi

echo "[1/3] 检查Python环境... OK"
echo ""

# 安装依赖
echo "[2/3] 安装依赖包..."
pip3 install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo "[错误] 依赖安装失败"
    exit 1
fi
echo "依赖安装完成"
echo ""

# 运行程序
echo "[3/3] 启动标注程序..."
echo "========================================"
echo ""
python3 main.py "$@"

echo ""
echo "========================================"
echo "程序执行完毕"

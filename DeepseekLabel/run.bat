@echo off
echo ========================================
echo 数据结构知识图谱标注工具
echo ========================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请安装Python 3.8+
    pause
    exit /b 1
)

echo [1/3] 检查Python环境... OK
echo.

REM 安装依赖
echo [2/3] 安装依赖包...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo 依赖安装完成
echo.

REM 运行程序
echo [3/3] 启动标注程序...
echo ========================================
echo.
python main.py %*

echo.
echo ========================================
echo 程序执行完毕
pause

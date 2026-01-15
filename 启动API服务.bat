@echo off
chcp 65001 >nul
echo ========================================
echo   验证码识别API服务启动中...
echo ========================================
echo.

REM 检查FastAPI是否安装
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo [错误] 未安装FastAPI，正在安装...
    pip install fastapi uvicorn python-multipart jinja2
    echo.
)

echo [信息] 启动API服务...
echo.
echo ========================================
echo   服务地址: http://localhost:8000
echo   API文档: http://localhost:8000/docs
echo   Swagger: http://localhost:8000/docs
echo   ReDoc:  http://localhost:8000/redoc
echo ========================================
echo.
echo 按 Ctrl+C 停止服务
echo.

python api_service.py

pause

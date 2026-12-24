```bat
@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not defined XDOJ_BASE (
    echo 请先设置 XDOJ_BASE、XDOJ_USER_ID 和 XDOJ_COOKIE。
    echo 可参考 README.md 中的配置方法。
    pause
    exit /b 1
)

python xdoj_monitor.py
pause
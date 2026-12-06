@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
if defined ARCHREVIEW_PYTHON goto custom
where uv >nul 2>&1
if not errorlevel 1 goto uv
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>&1
if not errorlevel 1 goto launcher
python -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>&1
if not errorlevel 1 goto python
echo 未找到可用的 Python 3.11 或更新版本。
echo 请安装 Python 并加入 PATH，或设置 ARCHREVIEW_PYTHON 为 python.exe 的完整路径。
pause
exit /b 1
:uv
uv run --no-project --python 3.11 start.py
goto finished
:custom
"%ARCHREVIEW_PYTHON%" "%~dp0start.py"
goto finished
:launcher
py -3 "%~dp0start.py"
goto finished
:python
python "%~dp0start.py"
:finished
if not errorlevel 1 exit /b 0
echo 启动或运行出错，请查看上方信息。
pause
exit /b 1

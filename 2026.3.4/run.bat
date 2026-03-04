@echo off
setlocal

where python >nul 2>nul
if %errorlevel%==0 (
  set PY=python
) else (
  where py >nul 2>nul
  if %errorlevel%==0 (
    set PY=py
  ) else (
    echo 未检测到 Python（命令 python/py 均不可用）。
    echo 请先安装 Python 3.10+ 并勾选“Add python.exe to PATH”，然后重新打开终端再运行本脚本。
    exit /b 1
  )
)

if not exist ".venv" (
  %PY% -m venv .venv
)

".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
".\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --port 8000


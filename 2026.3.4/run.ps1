$ErrorActionPreference = 'Stop'

function Find-Python {
  $candidates = @('python', 'py')
  foreach ($c in $candidates) {
    try {
      $cmd = Get-Command $c -ErrorAction Stop
      return $cmd.Source
    } catch {}
  }
  return $null
}

$python = Find-Python
if (-not $python) {
  Write-Host '未检测到 Python（命令 python/py 均不可用）。' -ForegroundColor Red
  Write-Host '请先安装 Python 3.10+ 并在安装界面勾选 Add python.exe to PATH，然后重新打开终端再运行本脚本。' -ForegroundColor Yellow
  exit 1
}

$venvPython = '.\.venv\Scripts\python.exe'

if (-not (Test-Path $venvPython)) {
  Write-Host '正在创建/修复虚拟环境 .venv ...' -ForegroundColor Cyan
  & $python -m venv .venv
}

if (-not (Test-Path $venvPython)) {
  Write-Host '虚拟环境创建失败：未找到 .venv\Scripts\python.exe' -ForegroundColor Red
  Write-Host '请确认对当前目录有写权限，或尝试以管理员身份重新运行 PowerShell。'
  exit 1
}

& $venvPython -m pip install -r requirements.txt
& $venvPython -m uvicorn app.main:app --reload --port 8000


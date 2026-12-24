# Cài hệ làm video vui. Chạy lại nhiều lần được, không ghi đè phim đã làm.
# powershell -ExecutionPolicy Bypass -File cai_dat.ps1 [-Goc C:\VideoVui] [-KhongPhanMem] [-KhongMoHinh] [-NhaClaude <thư mục .claude>]
param([string]$Goc = "C:\VideoVui", [string]$NhaClaude = "", [switch]$KhongPhanMem, [switch]$KhongMoHinh)
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch {}
$Goi = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $NhaClaude) { $NhaClaude = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE ".claude" } }
function Update-DuongDan { $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User") + ";" + $env:Path }
function Test-Lenh($t) { [bool](Get-Command $t -ErrorAction SilentlyContinue) }
function Get-Py312 {
    foreach ($p in @("$env:LocalAppData\Programs\Python\Python312\python.exe", "$env:ProgramFiles\Python312\python.exe")) { if (Test-Path $p) { return $p } }
    if (Test-Lenh "py") { $r = & py -3.12 -c "import sys;print(sys.executable)"; if ($LASTEXITCODE -eq 0) { return $r } }
    return $null
}
function Install-GoiPhanMem($id) {
    if (-not (Test-Lenh "winget")) { throw "Máy chưa có winget. Cài 'App Installer' trong Microsoft Store, hoặc tự cài $id rồi chạy lại." }
    Write-Host "  cài $id"; & winget install --id $id -e --source winget --accept-source-agreements --accept-package-agreements | Out-Host; Update-DuongDan
}

Write-Host "1/5 Phần mềm nền"
if (-not $KhongPhanMem) {
    if (-not (Get-Py312)) { Install-GoiPhanMem "Python.Python.3.12" }
    if (-not (Test-Lenh "ffmpeg")) { Install-GoiPhanMem "Gyan.FFmpeg" }
    if (-not (Test-Lenh "npm")) { Install-GoiPhanMem "OpenJS.NodeJS.LTS" }
    if (-not (Test-Lenh "codex.cmd")) { Write-Host "  cài Codex CLI"; & npm.cmd install -g "@openai/codex" | Out-Host; Update-DuongDan }
}
$Py = Get-Py312; if (-not $Py) { throw "Chưa có Python 3.12" }

Write-Host "2/5 Chép hệ vào $Goc"
New-Item -ItemType Directory -Force $Goc, "$Goc\phim" | Out-Null
& robocopy "$Goi\he" "$Goc\he" /E /XD __pycache__ .venv mo-hinh /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "Chép file lỗi (robocopy $LASTEXITCODE)" }
if (-not (Test-Path "$Goc\so-tay")) { Copy-Item "$Goi\so-tay" "$Goc\so-tay" -Recurse } else { Write-Host "  giữ nguyên so-tay đang có (có thể đã ghi bài học mới)" }

New-Item -ItemType Directory -Force "$Goc\san-pham" | Out-Null
foreach ($f in Get-ChildItem "$Goi\san-pham" -File) { if (-not (Test-Path "$Goc\san-pham\$($f.Name)")) { Copy-Item $f.FullName "$Goc\san-pham" } }      # kho đang dùng thì giữ
foreach ($f in Get-ChildItem "$Goi\so-tay" -File) { if (-not (Test-Path "$Goc\so-tay\$($f.Name)")) { Copy-Item $f.FullName "$Goc\so-tay"; Write-Host "  thêm so-tay\$($f.Name)" } }

Write-Host "3/5 Thư viện Python"
$Vpy = "$Goc\he\.venv\Scripts\python.exe"
if (-not (Test-Path $Vpy)) { & $Py -m venv "$Goc\he\.venv"; if ($LASTEXITCODE) { throw "Không tạo được venv" } }
& $Vpy -m pip install --disable-pip-version-check -q -r "$Goc\he\yeu_cau.txt" | Out-Host; if ($LASTEXITCODE) { throw "Cài thư viện lỗi" }

Write-Host "4/5 Skill, agent cho Claude"
$Sao = Join-Path $NhaClaude ("sao-luu-video-vui-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
$Utf8 = New-Object System.Text.UTF8Encoding $false
function Copy-CoSaoLuu($nguon, $dich, $ten) {      # đã có file cùng tên thì cất bản cũ trước khi thay
    if (Test-Path $dich) { New-Item -ItemType Directory -Force $Sao | Out-Null; Move-Item $dich (Join-Path $Sao $ten) }
    New-Item -ItemType Directory -Force (Split-Path $dich) | Out-Null; Copy-Item $nguon $dich -Recurse
}
foreach ($d in Get-ChildItem "$Goi\claude\skills" -Directory) {
    $dich = Join-Path $NhaClaude "skills\$($d.Name)"
    if ($d.Name -in "humanizer", "last30days" -and (Test-Path $dich)) { Write-Host "  giữ $($d.Name) đang có"; continue }
    Copy-CoSaoLuu $d.FullName $dich "skill-$($d.Name)"
}
Copy-CoSaoLuu "$Goi\claude\agents\art-director.md" (Join-Path $NhaClaude "agents\art-director.md") "art-director.md"
if (-not (Test-Path "$Goc\CLAUDE.md")) { Copy-Item "$Goi\claude\CLAUDE.md" "$Goc\CLAUDE.md" }
$Sua = @("$Goc\CLAUDE.md", (Join-Path $NhaClaude "agents\art-director.md"), (Join-Path $NhaClaude "skills\tim-san-pham\SKILL.md"), (Join-Path $NhaClaude "skills\lam-video-vui\SKILL.md"), (Join-Path $NhaClaude "skills\viet-kich-ban-vui\SKILL.md"))
foreach ($f in $Sua) { $s = [IO.File]::ReadAllText($f, $Utf8); [IO.File]::WriteAllText($f, $s.Replace("{{GOC/}}", $Goc.Replace("\", "/")).Replace("{{GOC}}", $Goc), $Utf8) }
if (Test-Path $Sao) { Write-Host "  bản cũ cùng tên đã cất ở $Sao" }

Write-Host "5/5 Mô hình giọng và máy nghe (khoảng 2-3 GB, tải một lần)"
if (-not $KhongMoHinh) { & $Vpy -X utf8 "$Goc\he\tai_mo_hinh.py" | Out-Host; if ($LASTEXITCODE) { throw "Tải mô hình lỗi, kiểm mạng rồi chạy lại" } }
& $Vpy -X utf8 "$Goc\he\kiem_may.py" | Out-Host
Write-Host "Xong. Mở Claude Code ở thư mục $Goc"

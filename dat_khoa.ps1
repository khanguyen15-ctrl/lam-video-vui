# Chủ kênh tự chạy để nhập khóa ScrapeCreators. Khóa chỉ nằm trên máy này, không vào repo, không hiện trên màn hình.
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch {}
$k = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR((Read-Host "Dán khóa ScrapeCreators rồi Enter (chữ sẽ bị che)" -AsSecureString))).Trim()
if ($k -notmatch '^[A-Za-z0-9_\-]{16,}$') { throw "Khóa trống hoặc có ký tự lạ, chưa ghi gì" }
$d = Join-Path $env:USERPROFILE ".config\last30days"; $f = Join-Path $d ".env"; New-Item -ItemType Directory -Force $d | Out-Null
$cu = @(); if (Test-Path $f) { $cu = @([IO.File]::ReadAllLines($f) | Where-Object { $_ -notmatch '^\s*SCRAPECREATORS_API_KEY\s*=' }) }
[IO.File]::WriteAllLines($f, [string[]]($cu + "SCRAPECREATORS_API_KEY=$k"), (New-Object System.Text.UTF8Encoding $false))
Write-Host "Đã lưu khóa vào $f"

# Bắt buộc trên mỗi máy: chủ kênh nhập khóa ScrapeCreators CỦA MÌNH (đăng ký ở scrapecreators.com).
# Khóa được kiểm với ScrapeCreators rồi chỉ lưu trên máy này, không vào repo, không hiện trên màn hình.
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch {}
$k = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR((Read-Host "Dán khóa ScrapeCreators rồi Enter (chữ sẽ bị che)" -AsSecureString))).Trim()
if ($k -notmatch '^[A-Za-z0-9_\-]{16,}$') { throw "Khóa trống hoặc có ký tự lạ, chưa ghi gì" }
try { $r = Invoke-RestMethod -Uri "https://api.scrapecreators.com/v1/credit-balance" -Headers @{ "x-api-key" = $k } -TimeoutSec 30 }
catch { $m = if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode } else { "không nối được mạng" }; throw "ScrapeCreators không nhận khóa này ($m), chưa ghi gì" }
if ($null -eq $r.creditCount) { throw "ScrapeCreators trả lời lạ, chưa ghi gì" }
$d = Join-Path $env:USERPROFILE ".config\last30days"; $f = Join-Path $d ".env"; New-Item -ItemType Directory -Force $d | Out-Null
$cu = @(); if (Test-Path $f) { $cu = @([IO.File]::ReadAllLines($f) | Where-Object { $_ -notmatch '^\s*SCRAPECREATORS_API_KEY\s*=' }) }
[IO.File]::WriteAllLines($f, [string[]]($cu + "SCRAPECREATORS_API_KEY=$k"), (New-Object System.Text.UTF8Encoding $false))
Write-Host "Khóa đúng, còn $($r.creditCount) lượt. Đã lưu vào $f"

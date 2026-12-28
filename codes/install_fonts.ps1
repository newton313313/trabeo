# 把 ..\fonts 裡的 Trabeo 七款字型安裝到「目前使用者」的 Windows 字型（不需要系統管理員）。
# 在 codes 資料夾裡執行：  powershell -NoProfile -ExecutionPolicy Bypass -File .\install_fonts.ps1
# 重建字型（python build_fonts.py）之後再跑一次就會換成新版。加 -Remove 參數則是解除安裝。
param([switch]$Remove)

$src  = Join-Path $PSScriptRoot "..\fonts"
$dst  = Join-Path $env:LOCALAPPDATA "Microsoft\Windows\Fonts"
$reg  = "HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts"
$fams = [ordered]@{ "Trabeo" = "Trabeo"; "TrabeoBolt" = "Trabeo Bolt"; "TrabeoStep" = "Trabeo Step"; "TrabeoLeaf" = "Trabeo Leaf"
                     "TrabeoStar" = "Trabeo Star"; "TrabeoSplit" = "Trabeo Split"; "TrabeoLine" = "Trabeo Line" }

Add-Type -Namespace Win32 -Name Font -MemberDefinition @'
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern int AddFontResourceW(string f);
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern bool RemoveFontResourceW(string f);
[DllImport("user32.dll")] public static extern IntPtr SendMessageTimeoutW(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
'@

New-Item -ItemType Directory -Force $dst | Out-Null
if (-not (Test-Path $reg)) { New-Item -Path $reg -Force | Out-Null }

function Send-FontChange {                                                                 # WM_FONTCHANGE
    $r = [IntPtr]::Zero
    [void][Win32.Font]::SendMessageTimeoutW([IntPtr]0xffff, 0x001D, [IntPtr]::Zero, [IntPtr]::Zero, 2, 2000, [ref]$r)
}

# 換新版：一定要先整個移除、通知系統，再裝新的。直接蓋掉檔案的話，DirectWrite（Word、瀏覽器、ManimGL）
# 還記著舊檔的時間，會說「找不到檔案」（88985003），整款字型用不了。
$old = @($fams.Keys | Where-Object { Test-Path (Join-Path $dst "$_-Regular.ttf") })
if ($old.Count -and -not $Remove) {
    foreach ($k in $old) {
        $target = Join-Path $dst "$k-Regular.ttf"
        [void][Win32.Font]::RemoveFontResourceW($target)
        Remove-ItemProperty -Path $reg -Name "$($fams[$k]) Regular (TrueType)" -ErrorAction SilentlyContinue
        Remove-Item $target
    }
    Send-FontChange
    Start-Sleep -Seconds 3
    Write-Output "已先移除舊版 $($old.Count) 款"
}

foreach ($k in $fams.Keys) {
    $file   = "$k-Regular.ttf"
    $target = Join-Path $dst $file
    $value  = "$($fams[$k]) Regular (TrueType)"
    if (Test-Path $target) { [void][Win32.Font]::RemoveFontResourceW($target) }
    if ($Remove) {
        Remove-ItemProperty -Path $reg -Name $value -ErrorAction SilentlyContinue
        Remove-Item $target -ErrorAction SilentlyContinue
        Write-Output "已移除  $($fams[$k])"
        continue
    }
    Copy-Item (Join-Path $src $file) $target -Force
    Set-ItemProperty -Path $reg -Name $value -Value $target
    $n = [Win32.Font]::AddFontResourceW($target)
    Write-Output ("已安裝  {0,-13} -> {1}  (AddFontResource={2})" -f $fams[$k], $target, $n)
}
Send-FontChange
Start-Sleep -Seconds 2
Write-Output "登錄檔裡的 Trabeo："
Get-ItemProperty -Path $reg | Select-Object -Property "Trabeo*" | Format-List

if (-not $Remove) {
    Add-Type -AssemblyName System.Drawing
    $have = (New-Object System.Drawing.Text.InstalledFontCollection).Families | Where-Object { $_.Name -like "Trabeo*" } | ForEach-Object { $_.Name }
    Write-Output ("Windows 已安裝字型清單裡看得到：" + ($have -join "、"))
}

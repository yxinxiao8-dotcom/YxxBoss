# 还原 setup.ps1 做的所有改动
$ErrorActionPreference = 'Continue'
$Home2 = Join-Path $env:LOCALAPPDATA 'McdLocker'
$f = Join-Path $Home2 'undo.json'
if (-not (Test-Path $f)) { Write-Host '没有找到还原记录。'; return }
$u = Get-Content -Raw -Encoding UTF8 $f | ConvertFrom-Json
foreach ($x in $u.inis) {
  $ini = Join-Path $x.folder 'desktop.ini'
  if (Test-Path -LiteralPath $ini) { (Get-Item -LiteralPath $ini -Force).Attributes = 'Normal'; Remove-Item -LiteralPath $ini -Force }
  if ($x.backup -and (Test-Path -LiteralPath $x.backup)) {
    Move-Item -LiteralPath $x.backup $ini; (Get-Item -LiteralPath $ini -Force).Attributes = 'Hidden, System'
  }
  if (Test-Path -LiteralPath $x.folder) { (Get-Item -LiteralPath $x.folder).Attributes = [IO.FileAttributes]$x.attr }
}
$moves = @($u.moves); [array]::Reverse($moves)
foreach ($m in $moves) { if (Test-Path -LiteralPath $m.to) { Move-Item -LiteralPath $m.to -Destination $m.from } }
foreach ($c in $u.created) {
  if ((Test-Path -LiteralPath $c) -and -not (Get-ChildItem -LiteralPath $c -Force | Where-Object Name -ne 'desktop.ini')) { Remove-Item -LiteralPath $c -Recurse -Force }
}
if ($null -ne $u.style) { Set-ItemProperty 'HKCU:\Control Panel\Desktop' WallpaperStyle ([string]$u.style) }
if ($null -ne $u.tile)  { Set-ItemProperty 'HKCU:\Control Panel\Desktop' TileWallpaper ([string]$u.tile) }
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern bool SystemParametersInfo(int a,int b,string c,int d);'
[W.U]::SystemParametersInfo(0x14, 0, $u.wallpaper, 3) | Out-Null
Rename-Item $f 'undo-done.json' -Force
Write-Host '已还原：文件放回原处、文件夹图标和壁纸恢复。在桌面按 F5 刷新。'

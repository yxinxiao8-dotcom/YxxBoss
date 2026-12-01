# 麦当劳文件取餐柜：整理桌面 + 换图标 + 把文件夹摆进格子 + 换壁纸
# 所有改动都会记录下来，运行 2-undo.bat 可以还原。
$ErrorActionPreference = 'Stop'
$Here    = Split-Path -Parent $MyInvocation.MyCommand.Path
$Home2   = Join-Path $env:LOCALAPPDATA 'McdLocker'
$Desktop = [Environment]::GetFolderPath('Desktop')

# ---------- 可调参数 ----------
$IconBase    = 130    # 1920x1080 下的图标大小（像素）
$NudgeX      = 0      # 图标整体左右微调（正数往右）
$NudgeY      = 0      # 图标整体上下微调（正数往下）
# 壁纸里 18 个格子的位置（按 1920x1080 计算）：列中心 x、行顶部 y、格子高
$ColX = 498, 729, 956, 1183, 1410, 1627
$RowY = 375, 603, 828
$CellH = 202

# ---------- 文件分类 ----------
$Categories = [ordered]@{
  '图片'     = 'jpg','jpeg','png','gif','bmp','webp','heic','svg','psd','ai','tif','tiff'
  '文档'     = 'doc','docx','pdf','txt','md','rtf','wps','pages'
  '表格'     = 'xls','xlsx','csv','et','numbers'
  '演示'     = 'ppt','pptx','dps','key'
  '视频'     = 'mp4','mov','avi','mkv','wmv','flv'
  '音频'     = 'mp3','wav','flac','m4a','aac'
  '压缩包'   = 'zip','rar','7z','tar','gz'
  '安装包'   = 'exe','msi'
  '常用软件' = 'lnk','url'
}
$IconOrder = 'big-burger','muffin','fries','wings','chicken-burger','fish-burger',
             'drumstick','pie','bag','double-cheese','cone','nuggets'

Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class McdDesk {
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }

  [ComImport, Guid("85CB6900-4D95-11CF-960C-0080C7F4EE85"), InterfaceType(ComInterfaceType.InterfaceIsDual)]
  interface IShellWindows {
    int Count { get; }
    [return: MarshalAs(UnmanagedType.IDispatch)] object Item(object index);
    [return: MarshalAs(UnmanagedType.IUnknown)] object _NewEnum();
    void Register(); void RegisterPending(); void Revoke(); void OnNavigate(); void OnActivated();
    [return: MarshalAs(UnmanagedType.IDispatch)]
    object FindWindowSW([MarshalAs(UnmanagedType.Struct)] ref object loc, [MarshalAs(UnmanagedType.Struct)] ref object root,
                        int swClass, out int hwnd, int options);
  }
  [ComImport, Guid("6D5140C1-7436-11CE-8034-00AA006009FA"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IServiceProvider { void QueryService(ref Guid sid, ref Guid iid, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
  [ComImport, Guid("000214E2-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IShellBrowser {
    void a1(); void a2(); void a3(); void a4(); void a5(); void a6(); void a7(); void a8(); void a9(); void a10(); void a11(); void a12();
    void QueryActiveShellView([MarshalAs(UnmanagedType.IUnknown)] out object view);
  }
  [ComImport, Guid("1af3a467-214f-4298-908e-06b03e0b39f9"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  public interface IFolderView2 {
    // IFolderView
    void GetCurrentViewMode(out uint m); void SetCurrentViewMode(uint m);
    void GetFolder(ref Guid riid, [MarshalAs(UnmanagedType.IUnknown)] out object ppv);
    void Item(int i, out IntPtr pidl); void ItemCount(uint flags, out int n);
    void Items(uint flags, ref Guid riid, [MarshalAs(UnmanagedType.IUnknown)] out object ppv);
    void GetSelectionMarkedItem(out int i); void GetFocusedItem(out int i);
    void GetItemPosition(IntPtr pidl, out POINT pt); void GetSpacing(ref POINT pt); void GetDefaultSpacing(out POINT pt);
    [PreserveSig] int GetAutoArrange(); void SelectItem(int i, uint flags);
    void SelectAndPositionItems(uint cidl, [MarshalAs(UnmanagedType.LPArray)] IntPtr[] apidl,
                                [MarshalAs(UnmanagedType.LPArray)] POINT[] apt, uint flags);
    // IFolderView2
    void b1(); void b2(); void b3(); void b4(); void b5(); void b6(); void b7();
    void SetCurrentFolderFlags(uint mask, uint flags); void GetCurrentFolderFlags(out uint flags);
    void c1(); void c2(); void c3();
    void GetItem(int i, ref Guid riid, [MarshalAs(UnmanagedType.IUnknown)] out object ppv);
    void d1(); void d2(); void d3(); void d4(); void d5();
    void SetViewModeAndIconSize(int mode, int size); void GetViewModeAndIconSize(out int mode, out int size);
  }
  [ComImport, Guid("43826d1e-e718-42ee-bc55-a1e261c37bfe"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IShellItem { void e1(); void e2(); void GetDisplayName(uint sigdn, [MarshalAs(UnmanagedType.LPWStr)] out string name); }

  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern int GetSystemMetrics(int i);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern bool SystemParametersInfo(int a, int b, string c, int d);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern bool SystemParametersInfo(int a, int b, System.Text.StringBuilder c, int d);
  [DllImport("shell32.dll")] public static extern void SHChangeNotify(int e, uint f, IntPtr a, IntPtr b);

  public static string GetWallpaper() { var sb = new System.Text.StringBuilder(520); SystemParametersInfo(0x73, 520, sb, 0); return sb.ToString(); }

  public static IFolderView2 Desktop() {
    var t = Type.GetTypeFromCLSID(new Guid("9BA05972-F6A8-11CF-A442-00A0C90A8F39"));
    var sw = (IShellWindows)Activator.CreateInstance(t);
    object o = null; int hwnd;
    var disp = sw.FindWindowSW(ref o, ref o, 8 /*SWC_DESKTOP*/, out hwnd, 1 /*SWFO_NEEDDISPATCH*/);
    var sp = (IServiceProvider)disp;
    Guid sid = new Guid("4C96BE40-915C-11CF-99D3-00AA004AE837"), iid = typeof(IShellBrowser).GUID;
    object b; sp.QueryService(ref sid, ref iid, out b);
    object v; ((IShellBrowser)b).QueryActiveShellView(out v);
    return (IFolderView2)v;
  }
  public static int Count(IFolderView2 fv) { int n; fv.ItemCount(2 /*SVGIO_ALLVIEW*/, out n); return n; }
  public static string PathOf(IFolderView2 fv, int i) {
    Guid g = typeof(IShellItem).GUID; object o; fv.GetItem(i, ref g, out o);
    string s; try { ((IShellItem)o).GetDisplayName(0x80058000 /*FILESYSPATH*/, out s); return s; } catch { return null; }
  }
  public static void Prep(IFolderView2 fv, int iconSize) {
    fv.SetCurrentFolderFlags(0x80001, 0);   // 关掉「自动排列」和「对齐网格」
    fv.SetViewModeAndIconSize(1, iconSize);
  }
  public static POINT Spacing(IFolderView2 fv) { var p = new POINT(); fv.GetSpacing(ref p); return p; }
  public static void Place(IFolderView2 fv, int i, int x, int y) {
    IntPtr pidl; fv.Item(i, out pidl);
    try { fv.SelectAndPositionItems(1, new[] { pidl }, new[] { new POINT { X = x, Y = y } }, 0x80 /*SVSI_POSITIONITEM*/); }
    finally { Marshal.FreeCoTaskMem(pidl); }
  }
}
'@

[McdDesk]::SetProcessDPIAware() | Out-Null
$W = [McdDesk]::GetSystemMetrics(0); $H = [McdDesk]::GetSystemMetrics(1)
Write-Host "屏幕分辨率: $W x $H   桌面: $Desktop"

# ---------- 1. 规划整理方案 ----------
$skipNames = @('desktop.ini','thumbs.db')
$items = Get-ChildItem -LiteralPath $Desktop -Force | Where-Object {
  -not ($_.Attributes -band [IO.FileAttributes]::Hidden) -and ($skipNames -notcontains $_.Name.ToLower()) -and
  -not ($Here.StartsWith($_.FullName + '\') -or $Here -eq $_.FullName)
}
$folders = @($items | Where-Object PSIsContainer | Sort-Object Name)
$files   = @($items | Where-Object { -not $_.PSIsContainer })

$plan = [ordered]@{}   # 分类文件夹名 -> 要移进去的文件
foreach ($f in $files) {
  $ext = $f.Extension.TrimStart('.').ToLower(); $cat = '其他'
  foreach ($k in $Categories.Keys) { if ($Categories[$k] -contains $ext) { $cat = $k; break } }
  if (-not $plan.Contains($cat)) { $plan[$cat] = New-Object System.Collections.ArrayList }
  [void]$plan[$cat].Add($f)
}
$catNames  = @($plan.Keys | Where-Object { $folders.Name -notcontains $_ })   # 需要新建的分类文件夹
$existing  = @($folders)
$slots     = 18 - $catNames.Count
$overflow  = @()
if ($existing.Count -gt $slots) {
  $slots = [Math]::Max(0, $slots - 1)
  $overflow = @($existing | Select-Object -Skip $slots); $existing = @($existing | Select-Object -First $slots)
}

Write-Host "`n========= 整理方案 ========="
foreach ($k in $plan.Keys) { Write-Host ("  [{0}] <- {1} 个文件" -f $k, $plan[$k].Count) }
if ($overflow.Count) { Write-Host ("  [更多文件夹] <- {0} 个文件夹（格子不够放）: {1}" -f $overflow.Count, ($overflow.Name -join '、')) }
Write-Host ("  保留原有文件夹: {0}" -f (($existing.Name) -join '、'))
Write-Host "  然后：给这些文件夹换上食物图标、摆进 18 个格子、换壁纸。"
Write-Host "  （回收站、公共桌面快捷方式不移动，会排在左边门的位置）"
$ans = Read-Host "`n输入 Y 开始，其他键取消"
if ($ans -notmatch '^[Yy]') { Write-Host '已取消，什么都没改。'; return }

# ---------- 2. 复制素材 + 记录还原信息 ----------
New-Item -ItemType Directory -Force -Path $Home2 | Out-Null
Copy-Item -Recurse -Force (Join-Path $Here 'icons') $Home2
Copy-Item -Force (Join-Path $Here 'wallpaper-*.png') $Home2
$undo = @{ moves = @(); created = @(); inis = @();
           wallpaper = [McdDesk]::GetWallpaper();
           style = (Get-ItemProperty 'HKCU:\Control Panel\Desktop').WallpaperStyle;
           tile  = (Get-ItemProperty 'HKCU:\Control Panel\Desktop').TileWallpaper }
function Save-Undo { $undo | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 (Join-Path $Home2 'undo.json') }
Save-Undo

function Move-Safe($src, $dstDir) {
  $name = Split-Path $src -Leaf; $dst = Join-Path $dstDir $name; $n = 1
  while (Test-Path -LiteralPath $dst) {
    $base = [IO.Path]::GetFileNameWithoutExtension($name); $ext = [IO.Path]::GetExtension($name)
    $dst = Join-Path $dstDir ("{0} ({1}){2}" -f $base, $n++, $ext)
  }
  Move-Item -LiteralPath $src -Destination $dst
  $script:undo.moves += ,@{ from = $src; to = $dst }; Save-Undo
}
function Ensure-Folder($name) {
  $p = Join-Path $Desktop $name
  if (-not (Test-Path -LiteralPath $p)) { New-Item -ItemType Directory -Path $p | Out-Null; $script:undo.created += $p; Save-Undo }
  return $p
}

# ---------- 3. 移动文件 ----------
foreach ($k in $plan.Keys) { $d = Ensure-Folder $k; foreach ($f in $plan[$k]) { Move-Safe $f.FullName $d } }
if ($overflow.Count) { $d = Ensure-Folder '更多文件夹'; foreach ($f in $overflow) { Move-Safe $f.FullName $d } }

# 最终放进格子的文件夹顺序：原有文件夹 -> 分类文件夹 -> 更多文件夹
$cellFolders = @($existing | ForEach-Object FullName) + @($catNames | ForEach-Object { Join-Path $Desktop $_ })
if ($overflow.Count) { $cellFolders += (Join-Path $Desktop '更多文件夹') }

# ---------- 4. 换文件夹图标（desktop.ini） ----------
$i = 0
foreach ($p in $cellFolders) {
  $ico = Join-Path $Home2 ("icons\{0}.ico" -f $IconOrder[$i % $IconOrder.Count]); $i++
  $ini = Join-Path $p 'desktop.ini'; $bak = $null
  if (Test-Path -LiteralPath $ini) {
    $bak = "$ini.mcdbak"; (Get-Item -LiteralPath $ini -Force).Attributes = 'Normal'; Copy-Item -LiteralPath $ini $bak -Force
  }
  Set-Content -LiteralPath $ini -Encoding Unicode -Value "[.ShellClassInfo]`r`nIconResource=$ico,0`r`n"
  (Get-Item -LiteralPath $ini -Force).Attributes = 'Hidden, System'
  $dir = Get-Item -LiteralPath $p; $undo.inis += ,@{ folder = $p; backup = $bak; attr = [int]$dir.Attributes }
  $dir.Attributes = $dir.Attributes -bor [IO.FileAttributes]::ReadOnly
}
Save-Undo
[McdDesk]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)

# ---------- 5. 换壁纸（填充） ----------
$wp = if ($W -gt 1920) { 'wallpaper-clean-2560x1440.png' } else { 'wallpaper-clean-1920x1080.png' }
$wpPath = Join-Path $Home2 $wp
Set-ItemProperty 'HKCU:\Control Panel\Desktop' WallpaperStyle '10'
Set-ItemProperty 'HKCU:\Control Panel\Desktop' TileWallpaper '0'
[McdDesk]::SystemParametersInfo(0x14, 0, $wpPath, 3) | Out-Null

# ---------- 6. 把图标摆进格子 ----------
Start-Sleep -Seconds 2
$fv = [McdDesk]::Desktop()
$s  = [Math]::Max($W / 1920.0, $H / 1080.0)
$ox = ($W - 1920 * $s) / 2; $oy = ($H - 1080 * $s) / 2
$iconSize = [Math]::Max(48, [Math]::Min(256, [int]($IconBase * $s)))
[McdDesk]::Prep($fv, $iconSize)
Start-Sleep -Milliseconds 800
$sp = [McdDesk]::Spacing($fv)

$index = @{}
for ($k = 0; $k -lt [McdDesk]::Count($fv); $k++) { $p = [McdDesk]::PathOf($fv, $k); if ($p) { $index[$p.ToLower()] = $k } }
$cell = 0; $placed = @{}
foreach ($p in $cellFolders) {
  $k = $index[$p.ToLower()]; if ($null -eq $k) { $cell++; continue }
  $cx = $ox + ($ColX[$cell % 6] + $NudgeX) * $s
  $cy = $oy + ($RowY[[Math]::Floor($cell / 6)] + $NudgeY) * $s
  [McdDesk]::Place($fv, $k, [int]($cx - $sp.X / 2), [int]($cy + 6 * $s)); $placed[$k] = 1; $cell++
}
# 其它没整理的图标（回收站等）排在左边门的位置
$y = [int](20 * $s)
for ($k = 0; $k -lt [McdDesk]::Count($fv); $k++) {
  if ($placed.ContainsKey($k)) { continue }
  [McdDesk]::Place($fv, $k, [int](20 * $s), $y); $y += $sp.Y
}

Write-Host "`n完成！共整理 $($cellFolders.Count) 个格子。"
Write-Host "图标没刷新的话，在桌面按 F5；位置不准可以改脚本开头的 NudgeX / NudgeY / IconBase 再运行一次。"
Write-Host "想全部还原：运行 2-undo.bat"

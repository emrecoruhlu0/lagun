# Install a per-user shortcut. No administrator privileges or background service.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = (Get-Command pythonw.exe -CommandType Application | Select-Object -First 1).Source
$desktop = [Environment]::GetFolderPath('Desktop')
$link = Join-Path $desktop ("Lag" + [char]0xfc + "n.lnk")
$icon = Join-Path $root 'ufuk\lagun.ico'
$arguments = '-X utf8 -m ufuk.desktop'
if (!(Test-Path -LiteralPath $icon) -or !(Test-Path -LiteralPath (Join-Path $root 'ufuk\desktop.py'))) {
    throw 'Lagunun proje dosyalari bulunamadi.'
}
$ws = New-Object -ComObject WScript.Shell
$shortcut = $ws.CreateShortcut($link)
if ((Test-Path -LiteralPath $link) -and ($shortcut.Arguments -ne $arguments -or $shortcut.WorkingDirectory -ne $root)) {
    throw "Ayni isimde farkli bir kisayol var. $link"
}
$shortcut.TargetPath = $python
$shortcut.Arguments = $arguments
$shortcut.WorkingDirectory = $root
$shortcut.IconLocation = "$icon,0"
$shortcut.Description = 'Evrim laboratuvari - yeni bir simulasyon baslat veya katil'
$shortcut.Save()
Write-Output $link

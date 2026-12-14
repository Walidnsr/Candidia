$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$desktop = [Environment]::GetFolderPath("Desktop")
$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut((Join-Path $desktop "Candidia.lnk"))
$sc.TargetPath       = (Join-Path $dir "Lancer_Candidia.bat")
$sc.WorkingDirectory = $dir
$sc.IconLocation     = (Join-Path $dir "Candidia.ico")
$sc.Description       = "Candidia - Candidatures Spontanees"
$sc.Save()
Write-Host ""
Write-Host "  Raccourci Candidia cree sur le Bureau !" -ForegroundColor Green
Write-Host ""

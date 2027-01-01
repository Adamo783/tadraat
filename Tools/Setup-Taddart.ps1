# TADDART - first launch on the Windows PC.
# Copies Epic's Third Person template from the installed engine, opens the project
# and lets Unreal Editor build the village level. Overwrites nothing.
param([string]$EngineRoot, [int]$TimeoutMinutes = 60)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$project = Join-Path $root 'Taddart.uproject'

# Engine
if (-not $EngineRoot) {
    $key = Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue
    if ($key) { $EngineRoot = $key.InstalledDirectory }
}
if (-not $EngineRoot) { throw 'Unreal Engine 5.9 not found. Install it from the Epic Games Launcher, or pass -EngineRoot "D:\...\UE_5.9".' }
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path $editor)) { throw "Not found: $editor" }
if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) { throw 'Close Unreal Editor first.' }
Write-Host "Engine: $EngineRoot"

# Playable character: Epic's template, kept out of Git
$content = Join-Path $root 'Content'
if (Test-Path (Join-Path $content 'ThirdPerson')) { Write-Host 'Template: already present' }
else {
    $templates = Join-Path $EngineRoot 'Templates'
    $source = Join-Path $templates 'TP_ThirdPersonBP'
    if (-not (Test-Path (Join-Path $source 'Content\ThirdPerson'))) {
        throw "Third Person template not found in $source. In the launcher: UE 5.9 > Options > Templates and Feature Packs."
    }
    # Shared packs first: ThirdPerson arrives last, so an interrupted copy is retried.
    $defs = Get-Content (Join-Path $source 'Config\TemplateDefs.ini') -Raw
    foreach ($m in [regex]::Matches($defs, 'SharedContentPacks=\(MountName="(\w+)",\s*DetailLevels=\("?(\w+)')) {
        $mount = $m.Groups[1].Value
        $pack = Join-Path $templates "TemplateResources\$($m.Groups[2].Value)\$mount\Content"
        if (-not (Test-Path $pack)) { throw "Shared template content not found: $pack" }
        $target = Join-Path $content $mount
        New-Item -ItemType Directory -Force $target | Out-Null
        Copy-Item (Join-Path $pack '*') $target -Recurse -Force
        Write-Host "Template: copied $mount"
    }
    Get-ChildItem (Join-Path $source 'Content') | Sort-Object { $_.Name -eq 'ThirdPerson' } |
        ForEach-Object { Copy-Item $_.FullName $content -Recurse -Force }
    Write-Host 'Template: copied ThirdPerson'
}

# Village
if (Test-Path (Join-Path $content 'Taddart\Maps\L_Village.umap')) {
    Write-Host 'Village: already built, opening the project'
    Start-Process $editor "`"$project`""
    exit 0
}
$report = Join-Path $root 'Saved\Taddart\build_village.json'
if (Test-Path $report) { Remove-Item $report }
Write-Host 'Opening Unreal. The first launch compiles shaders and can take a long time...'
$process = Start-Process $editor "`"$project`" -ExecCmds=`"py build_village.py`"" -PassThru
$deadline = (Get-Date).AddMinutes($TimeoutMinutes)
while (-not (Test-Path $report)) {
    if ($process.HasExited) { throw "Unreal closed before finishing. See $root\Saved\Logs\Taddart.log" }
    if ((Get-Date) -gt $deadline) { throw "No answer after $TimeoutMinutes minutes. In the Unreal console, type: py build_village.py" }
    Start-Sleep -Seconds 2
}
Start-Sleep -Seconds 1
$r = Get-Content $report -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($w in $r.warnings) { Write-Host "WARNING: $w" }
if (-not $r.ok) { Write-Host "FAILED: $($r.error)"; Write-Host "Details: $report"; exit 1 }
Write-Host "Village built: $($r.map) ($($r.boxes) blocks). In Unreal, press Play (Alt+P)."

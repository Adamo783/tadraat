# TADDART - C++ build, Blueprint compilation, data validation, automated tests.
# Close Unreal Editor first. Reports go to Saved\TaddartChecks.
param([string]$EngineRoot, [string]$ProjectRoot = (Get-Location).Path, [string]$TestFilter = 'Taddart', [switch]$SkipBuild)
$ErrorActionPreference = 'Stop'

$uproject = Get-ChildItem $ProjectRoot -Filter *.uproject | Select-Object -First 1
if (-not $uproject) { throw "No .uproject in $ProjectRoot" }
if (-not $EngineRoot) {
    $key = Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue
    if (-not $key) { throw 'Unreal Engine 5.9 not found; pass -EngineRoot' }
    $EngineRoot = $key.InstalledDirectory
}
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
if (-not (Test-Path $editor)) { throw "Not found: $editor" }
if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) { throw 'Close Unreal Editor first.' }

$project = $uproject.FullName
$out = Join-Path $uproject.DirectoryName ('Saved\TaddartChecks\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force $out | Out-Null

# One raw argument string: Unreal needs the quotes inside -Name="value with spaces".
function Invoke-Step([string]$Name, [string]$Exe, [string]$Arguments) {
    Write-Host "== $Name"
    $p = Start-Process -FilePath $Exe -ArgumentList $Arguments -NoNewWindow -Wait -PassThru
    if ($p.ExitCode -ne 0) { Write-Host "FAILED: $Name (exit code $($p.ExitCode)). Logs: $out"; exit 1 }
}

if (-not (Test-Path (Join-Path $uproject.DirectoryName 'Source'))) { Write-Host '== C++ build: skipped, Blueprint-only project' }
elseif (-not $SkipBuild) {
    $target = Get-ChildItem (Join-Path $uproject.DirectoryName 'Source') -Filter *Editor.Target.cs -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $target) { throw 'No *Editor.Target.cs in Source; use -SkipBuild for a Blueprint-only project' }
    $targetName = $target.Name -replace '\.Target\.cs$', ''
    Invoke-Step 'C++ build' (Join-Path $EngineRoot 'Engine\Build\BatchFiles\Build.bat') "$targetName Win64 Development -Project=`"$project`" -WaitMutex"
}
$common = '-unattended -nopause -nosplash -NullRHI'
Invoke-Step 'Blueprints' $editor "`"$project`" -run=CompileAllBlueprints $common -abslog=`"$out\blueprints.log`""
Invoke-Step 'Data validation' $editor "`"$project`" -run=DataValidation $common -abslog=`"$out\validation.log`""
Invoke-Step 'Tests' $editor "`"$project`" -ExecCmds=`"Automation RunTests $TestFilter;Quit`" -TestExit=`"Automation Test Queue Empty`" -ReportExportPath=`"$out\tests`" $common -abslog=`"$out\tests.log`""

# An exit code of 0 is not enough: a wrong filter runs zero tests.
$report = Join-Path $out 'tests\index.json'
if (-not (Test-Path $report)) { Write-Host "FAILED: no test report. See $out\tests.log"; exit 1 }
$r = Get-Content $report -Raw -Encoding UTF8 | ConvertFrom-Json
$passed = [int]$r.succeeded + [int]$r.succeededWithWarnings
Write-Host "Tests: $passed passed, $($r.failed) failed, $($r.notRun) not run"
if ($passed -eq 0 -or $r.failed -gt 0) { Write-Host 'FAILED: tests'; exit 1 }
Write-Host "All checks passed. Logs: $out"

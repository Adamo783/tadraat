# TADDART - read-only diagnostic of the Windows development PC. Changes nothing.
param([string]$EngineRoot, [string]$ProjectRoot = (Get-Location).Path, [int]$McpPort = 8000)

$script:Failures = 0
function Report([string]$State, [string]$Name, [string]$Detail) {
    if ($State -eq 'FAIL') { $script:Failures++ }
    Write-Host ("[{0,-4}] {1}: {2}" -f $State, $Name, $Detail)
}

# Unreal Engine
if (-not $EngineRoot) {
    $key = Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue
    if ($key) { $EngineRoot = $key.InstalledDirectory }
}
$versionFile = if ($EngineRoot) { Join-Path $EngineRoot 'Engine\Build\Build.version' }
if ($versionFile -and (Test-Path $versionFile)) {
    $v = Get-Content $versionFile -Raw | ConvertFrom-Json
    $state = if ($v.MajorVersion -eq 5 -and $v.MinorVersion -eq 9) { 'OK' } else { 'FAIL' }
    Report $state 'Unreal Engine' "$($v.MajorVersion).$($v.MinorVersion).$($v.PatchVersion) in $EngineRoot"
    foreach ($name in 'ModelContextProtocol', 'AllToolsets', 'ToolsetRegistry') {
        $found = Get-ChildItem (Join-Path $EngineRoot 'Engine\Plugins') -Recurse -Filter "$name.uplugin" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($found) { Report 'OK' "Engine plugin $name" $found.FullName } else { Report 'FAIL' "Engine plugin $name" 'not found' }
    }
} else { Report 'FAIL' 'Unreal Engine' '5.9 not found; pass -EngineRoot "C:\...\UE_5.9"' }

# Visual Studio with the C++ tools
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
if (Test-Path $vswhere) {
    $vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    if ($vs) {
        $msvc = (Get-ChildItem (Join-Path $vs 'VC\Tools\MSVC') -ErrorAction SilentlyContinue).Name -join ', '
        Report 'OK' 'Visual Studio C++' "$vs (MSVC $msvc)"
    } else { Report 'WARN' 'Visual Studio C++' 'installed without the C++ tools (only needed for C++)' }
} else { Report 'WARN' 'Visual Studio C++' 'not found (only needed for C++)' }

# Git, Git LFS, bash (used by the plugins' SessionStart hooks)
if (Get-Command git -ErrorAction SilentlyContinue) {
    Report 'OK' 'Git' (git --version)
    $lfs = git lfs version 2>$null
    if ($LASTEXITCODE -eq 0) { Report 'OK' 'Git LFS' $lfs } else { Report 'FAIL' 'Git LFS' 'not installed' }
} else { Report 'FAIL' 'Git' 'not found' }
$bash = Get-Command bash -ErrorAction SilentlyContinue
if ($bash) { Report 'OK' 'bash on PATH' $bash.Source }
else { Report 'WARN' 'bash on PATH' 'missing: the Epic plugin hook will not run (MCP tools still work)' }

# Project
$uproject = Get-ChildItem $ProjectRoot -Filter *.uproject | Select-Object -First 1
if ($uproject) {
    Report 'OK' 'Project' $uproject.FullName
    $enabled = (Get-Content $uproject.FullName -Raw | ConvertFrom-Json).Plugins | Where-Object Enabled | ForEach-Object Name
    foreach ($name in 'ModelContextProtocol', 'AllToolsets') {
        if ($enabled -contains $name) { Report 'OK' "Project plugin $name" 'enabled' }
        else { Report 'FAIL' "Project plugin $name" 'not enabled in the .uproject' }
    }
    if (Test-Path (Join-Path $ProjectRoot '.mcp.json')) { Report 'OK' '.mcp.json' 'present' }
    else { Report 'WARN' '.mcp.json' 'missing: run ModelContextProtocol.GenerateClientConfig ClaudeCode in the editor console' }
} else { Report 'WARN' 'Project' "no .uproject in $ProjectRoot" }

# MCP port: shows who listens, does not prove that the editor answers
$listener = Get-NetTCPConnection -LocalPort $McpPort -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($listener) { Report 'OK' "MCP port $McpPort" "held by $((Get-Process -Id $listener.OwningProcess).ProcessName)" }
else { Report 'WARN' "MCP port $McpPort" 'nobody is listening (editor closed or server stopped)' }

Write-Host "`n$script:Failures failure(s)."
exit [int]($script:Failures -gt 0)

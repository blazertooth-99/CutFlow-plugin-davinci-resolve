# CutFlow Studio v1.2.0 - One-Click Windows Installer Launcher (Python + Native PS Fallback)
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$InstallerPy = Join-Path $PSScriptRoot "install_resolve21.py"

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host " CutFlow Studio v1.2.0 - DaVinci Resolve 21 Studio Installer (Windows)" -ForegroundColor Cyan
Write-Host "============================================================================" -ForegroundColor Cyan

function Find-RealPython {
    $Candidates = @()
    $PyCoreDirs = Get-ChildItem "$env:LOCALAPPDATA\Python\pythoncore-*" -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending
    foreach ($d in $PyCoreDirs) {
        $Candidates += (Join-Path $d.FullName "python.exe")
    }
    $Candidates += @(
        "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe",
        "C:\Program Files\Python313\python.exe",
        "C:\Program Files\Python312\python.exe",
        "C:\Program Files\Python311\python.exe",
        "C:\Program Files\Python310\python.exe",
        "C:\Windows\py.exe"
    )

    # Check Windows Registry PythonCore installs
    foreach ($hive in @("HKCU:\Software\Python\PythonCore", "HKLM:\Software\Python\PythonCore")) {
        if (Test-Path $hive) {
            Get-ChildItem $hive -ErrorAction SilentlyContinue | ForEach-Object {
                $ip = Join-Path $_.PSPath "InstallPath"
                if (Test-Path $ip) {
                    $exe = (Get-ItemProperty $ip -ErrorAction SilentlyContinue).ExecutablePath
                    if ($exe) { $Candidates = @($exe) + $Candidates }
                    $defDir = (Get-ItemProperty $ip -ErrorAction SilentlyContinue)."(default)"
                    if ($defDir) { $Candidates = @((Join-Path $defDir "python.exe")) + $Candidates }
                }
            }
        }
    }

    foreach ($cand in $Candidates) {
        if ($cand -and (Test-Path $cand)) {
            try {
                $ver = & $cand --version 2>&1
                if ($LASTEXITCODE -eq 0 -and ($ver -match "Python 3")) {
                    return $cand
                }
            } catch {}
        }
    }

    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and ($cmd.Source -notlike "*WindowsApps*")) {
        try {
            $ver = & $cmd.Source --version 2>&1
            if ($LASTEXITCODE -eq 0 -and ($ver -match "Python 3")) {
                return $cmd.Source
            }
        } catch {}
    }
    return $null
}

$PythonExe = Find-RealPython

if ($PythonExe) {
    Write-Host "[PYTHON FOUND] $PythonExe" -ForegroundColor Green
    & $PythonExe $InstallerPy
    exit $LASTEXITCODE
}

Write-Host "[INFO] Standalone Python 3 belum terdeteksi di PATH/Registry. Menjalankan Native PowerShell Bundler & Installer..." -ForegroundColor Yellow

# 1. Native Bundle dist/CutFlow_Panel.py
$DistDir = Join-Path $RepoRoot "dist"
New-Item -ItemType Directory -Force -Path $DistDir | Out-Null
$BundleFile = Join-Path $DistDir "CutFlow_Panel.py"

$Modules = @(
    "src\core\constants.py",
    "src\core\lut_catalog.py",
    "src\color_engine\system_luts.py",
    "src\color_engine\copy_param_solver.py",
    "src\core\resolve_bridge.py",
    "src\ui\panel_app.py"
)

$Timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
$Sb = New-Object System.Text.StringBuilder
[void]$Sb.AppendLine("#!/usr/bin/env python")
[void]$Sb.AppendLine("# -*- coding: utf-8 -*-")
[void]$Sb.AppendLine('"""')
[void]$Sb.AppendLine("CutFlow Studio v1.2.0 - All-in-One 12-Node Grading & Copy Preset Plugin")
[void]$Sb.AppendLine("Generated: $Timestamp")
[void]$Sb.AppendLine('"""')

$RelImportRegex = [regex]'(?ms)^\s*from\s+\.+[A-Za-z0-9_.]*\s+import\s+\([^)]*\)|^\s*from\s+\.+[A-Za-z0-9_.]*\s+import\s+[^\r\n]+'

foreach ($m in $Modules) {
    $fullMod = Join-Path $RepoRoot $m
    $raw = [System.IO.File]::ReadAllText($fullMod, [System.Text.Encoding]::UTF8)
    $cleaned = $RelImportRegex.Replace($raw, "# [Bundled internal import omitted]")
    [void]$Sb.AppendLine("")
    [void]$Sb.AppendLine("# ==============================================================================")
    [void]$Sb.AppendLine("# MODULE: $($m -replace '\\','/')")
    [void]$Sb.AppendLine("# ==============================================================================")
    [void]$Sb.AppendLine($cleaned)
}

[void]$Sb.AppendLine("")
[void]$Sb.AppendLine("if __name__ == '__main__':")
[void]$Sb.AppendLine("    launch_cutflow_panel()")
[void]$Sb.AppendLine("else:")
[void]$Sb.AppendLine("    launch_cutflow_panel()")

$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($BundleFile, $Sb.ToString(), $Utf8NoBom)
Write-Host "[BUILD OK] Bundled 6 modules -> $BundleFile" -ForegroundColor Green

# 2. Create ~/CutFlow_Studio Working Folders
$WorkRoot = Join-Path $HOME "CutFlow_Studio"
foreach ($sub in @("Master_Templates", "Presets", "State_Cache", "Temp", "Custom_LUTs")) {
    New-Item -ItemType Directory -Force -Path (Join-Path $WorkRoot $sub) | Out-Null
}
$SpecJson = Join-Path $RepoRoot "assets\master_templates\TEMPLATE_SPECS.json"
if (Test-Path $SpecJson) {
    Copy-Item $SpecJson -Destination (Join-Path $WorkRoot "Master_Templates\TEMPLATE_SPECS.json") -Force
}

# 3. Deploy CutFlow_Panel.py to Resolve Scripts
$ResolveSys = "C:\ProgramData\Blackmagic Design\DaVinci Resolve"
$ResolveUsr = Join-Path $env:APPDATA "Blackmagic Design\DaVinci Resolve\Support"
$InstalledScripts = @()
$Warnings = @()

foreach ($sdir in @("$ResolveSys\Fusion\Scripts\Utility", "$ResolveSys\Fusion\Scripts\Color")) {
    try {
        New-Item -ItemType Directory -Force -Path $sdir | Out-Null
        $dst = Join-Path $sdir "CutFlow_Panel.py"
        Copy-Item $BundleFile -Destination $dst -Force
        $InstalledScripts += $dst
        Write-Host "[SCRIPT OK] Installed -> $dst" -ForegroundColor Green
    } catch {
        $Warnings += "Tidak memiliki izin tulis ke $sdir, menggunakan folder AppData pengguna."
    }
}

if ($InstalledScripts.Count -eq 0) {
    foreach ($udir in @("$ResolveUsr\Fusion\Scripts\Utility", "$ResolveUsr\Fusion\Scripts\Color")) {
        New-Item -ItemType Directory -Force -Path $udir | Out-Null
        $dst = Join-Path $udir "CutFlow_Panel.py"
        Copy-Item $BundleFile -Destination $dst -Force
        $InstalledScripts += $dst
        Write-Host "[SCRIPT USER OK] Installed -> $dst" -ForegroundColor Green
    }
}

# 4. Deploy 3 DCTL Shaders
$DctlSrc = Join-Path $RepoRoot "assets\dctl"
$DctlDst = "$ResolveSys\Support\LUT\CutFlow_DCTL"
$InstalledDctls = @()
try {
    New-Item -ItemType Directory -Force -Path $DctlDst | Out-Null
    Get-ChildItem $DctlSrc -Filter "*.dctl" | ForEach-Object {
        $dst = Join-Path $DctlDst $_.Name
        Copy-Item $_.FullName -Destination $dst -Force
        $InstalledDctls += $dst
        Write-Host "[DCTL OK]   Installed -> $dst" -ForegroundColor Green
    }
} catch {
    $FallbackDctl = Join-Path $WorkRoot "CutFlow_DCTL"
    New-Item -ItemType Directory -Force -Path $FallbackDctl | Out-Null
    Get-ChildItem $DctlSrc -Filter "*.dctl" | ForEach-Object {
        $dst = Join-Path $FallbackDctl $_.Name
        Copy-Item $_.FullName -Destination $dst -Force
        $InstalledDctls += $dst
    }
    $Warnings += "Folder ProgramData LUT membutuhkan Run as Admin; DCTL disalin ke $FallbackDctl."
}

# 5. Deploy 13 Categories / 101 Built-in .cube LUTs
$LutSrc = Join-Path $RepoRoot "LUT CutFlow"
$LutDst = "$ResolveSys\Support\LUT\CutFlow"
$CopyPresetDir = "$ResolveSys\Support\LUT\CutFlow_CopyPresets"
$TargetLutRoot = $LutDst

try {
    New-Item -ItemType Directory -Force -Path $LutDst | Out-Null
    New-Item -ItemType Directory -Force -Path $CopyPresetDir | Out-Null
    $probe = Join-Path $LutDst ".cutflow_test"
    [System.IO.File]::WriteAllText($probe, "ok")
    Remove-Item $probe -Force
} catch {
    $TargetLutRoot = Join-Path $WorkRoot "CutFlow_LUTs"
    New-Item -ItemType Directory -Force -Path $TargetLutRoot | Out-Null
    $Warnings += "Folder ProgramData LUT membutuhkan Run as Admin; 101 LUT disalin ke $TargetLutRoot."
}

$CatCount = 0
$LutCount = 0
Get-ChildItem $LutSrc -Directory | Sort-Object Name | ForEach-Object {
    $catDst = Join-Path $TargetLutRoot $_.Name
    New-Item -ItemType Directory -Force -Path $catDst | Out-Null
    $cubes = Get-ChildItem $_.FullName -Filter "*.cube"
    if ($cubes.Count -gt 0) { $CatCount++ }
    foreach ($c in $cubes) {
        Copy-Item $c.FullName -Destination (Join-Path $catDst $c.Name) -Force
        $LutCount++
    }
}
Write-Host "[LUT OK]    Synced $LutCount .cube LUTs across $CatCount categories -> $TargetLutRoot" -ForegroundColor Green

$Report = [ordered]@{
    timestamp = $Timestamp
    installer_mode = "PowerShell Native"
    bundle_path = $BundleFile
    installed_scripts = $InstalledScripts
    installed_dctls = $InstalledDctls
    installed_lut_categories = $CatCount
    installed_lut_files = $LutCount
    installed_lut_target = $TargetLutRoot
    work_root = $WorkRoot
    warnings = $Warnings
}
$ReportJson = $Report | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText((Join-Path $DistDir "install_report.json"), $ReportJson, $Utf8NoBom)

Write-Host "----------------------------------------------------------------------------"
Write-Host " Work Folder : $WorkRoot"
Write-Host " Scripts     : $($InstalledScripts.Count) installed"
Write-Host " DCTLs       : $($InstalledDctls.Count)/3 installed"
Write-Host " Built-in LUT: $LutCount files ($CatCount categories)"
foreach ($w in $Warnings) { Write-Host " ! $w" -ForegroundColor Yellow }
Write-Host "============================================================================" -ForegroundColor Cyan

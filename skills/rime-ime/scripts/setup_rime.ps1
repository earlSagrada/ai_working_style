# Sets up Weasel (小狼毫) + rime-ice (雾凇拼音) the way the owner uses it, on a fresh or existing Windows machine.
# Idempotent: re-run any time. Files that differ from the skill's copy are backed up as *.bak-<date> first.
#   .\setup_rime.ps1          # install / update config, deploy, verify
#   .\setup_rime.ps1 -Check   # only verify the compiled config
# Needs: Weasel installed (admin installer, owner's to-do), internet for first rime-ice / grammar model download.
param([switch]$Check, [int]$PageSize = 9,
      [string[]]$SchemaList = @('rime_ice', 't9', 'double_pinyin', 'double_pinyin_abc', 'double_pinyin_mspy'))

$ErrorActionPreference = 'Stop'
$cfg = Join-Path (Split-Path -Parent $PSScriptRoot) 'config'
$user = Join-Path $env:APPDATA 'Rime'
$utf8 = New-Object System.Text.UTF8Encoding($false)
$gramUrl = 'https://github.com/amzxyz/RIME-LMDG/releases/download/LTS/wanxiang-lts-zh-hans.gram'
$iceZip = 'https://github.com/iDvel/rime-ice/archive/refs/heads/main.zip'

$reg = Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Rime\Weasel', 'HKLM:\SOFTWARE\Rime\Weasel' -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $reg) { throw 'Weasel is not installed. Owner to-do: install it from https://github.com/rime/weasel/releases (admin), then re-run.' }
$root = $reg.WeaselRoot
Write-Host "Weasel: $root"

function Write-IfChanged([string]$path, [string]$text) {
    $text = $text -replace "`r`n", "`n"
    if (Test-Path $path) {
        $cur = [IO.File]::ReadAllText($path, $utf8) -replace "`r`n", "`n"
        if ($cur -eq $text) { return }
        Copy-Item $path "$path.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
    }
    [IO.File]::WriteAllText($path, $text, $utf8)
    Write-Host "written: $path"
}

if (-not $Check) {
    New-Item -ItemType Directory -Force $user | Out-Null

    if (-not (Test-Path "$user\rime_ice.schema.yaml")) {
        Write-Host 'Installing rime-ice into the user folder ...'
        $tmp = Join-Path $env:TEMP "rime-ice-$(Get-Random)"
        New-Item -ItemType Directory $tmp | Out-Null
        curl.exe -sL -o "$tmp\ice.zip" $iceZip
        Expand-Archive "$tmp\ice.zip" $tmp
        $src = (Get-ChildItem $tmp -Directory | Select-Object -First 1).FullName
        Get-ChildItem $src -Force | Where-Object { $_.Name -notin '.git', '.github', 'others' } | Copy-Item -Destination $user -Recurse -Force
        Remove-Item -Recurse -Force $tmp
    }

    $gram = "$user\wanxiang-lts-zh-hans.gram"
    if (-not (Test-Path $gram) -or (Get-Item $gram).Length -lt 100MB) {
        Write-Host 'Downloading grammar model (~380 MB) ...'
        curl.exe -sL -o $gram $gramUrl
    }

    foreach ($f in 'work_terms.dict.yaml', 'rime_ice.plus.dict.yaml') {
        Write-IfChanged "$user\$f" ([IO.File]::ReadAllText("$cfg\$f", $utf8))
    }
    $patch = [IO.File]::ReadAllText("$cfg\rime_ice.custom.yaml", $utf8)
    foreach ($s in $SchemaList | Where-Object { $_ -eq 'rime_ice' -or $_ -like 'double_pinyin*' }) {
        Write-IfChanged "$user\$s.custom.yaml" $patch
    }

    $def = "$user\default.custom.yaml"
    $text = if (Test-Path $def) { [IO.File]::ReadAllText($def, $utf8) -replace "`r`n", "`n" } else { '' }
    if ($text -match 'menu/page_size:') {
        $text = $text -replace 'menu/page_size:\s*\d+', "menu/page_size: $PageSize"
    } elseif ($text -match '(?m)^patch:') {
        $text = $text -replace '(?m)^patch:\n', "patch:`n  menu/page_size: $PageSize`n"
    } else {
        $list = ($SchemaList | ForEach-Object { "    - {schema: $_}" }) -join "`n"
        $text += "patch:`n  menu/page_size: $PageSize`n  schema_list:`n$list`n"
    }
    Write-IfChanged $def $text

    Write-Host 'Deploying (can take a few minutes on first run) ...'
    $p = Start-Process (Join-Path $root 'WeaselDeployer.exe') -ArgumentList '/deploy' -PassThru
    $p.WaitForExit(900000) | Out-Null
    Start-Sleep 60
}

$ok = $true
foreach ($s in $SchemaList | Where-Object { $_ -eq 'rime_ice' -or $_ -like 'double_pinyin*' }) {
    $b = "$user\build\$s.schema.yaml"
    if (-not (Test-Path $b)) { Write-Host "$s : NOT BUILT"; $ok = $false; continue }
    $t = [IO.File]::ReadAllText($b, $utf8)
    $r = [ordered]@{ grammar = $t -match 'wanxiang-lts-zh-hans'; work_dict = $t -match 'dictionary: "?rime_ice\.plus'; page = $t -match "page_size: $PageSize" }
    if ($r.Values -contains $false) { $ok = $false }
    Write-Host ("{0} : grammar={1} work_dict={2} page_size_{3}={4}" -f $s, $r.grammar, $r.work_dict, $PageSize, $r.page)
}
if ($ok) { Write-Host 'OK: all schemas compiled with grammar model, work dictionary and page size.' }
else { Write-Host 'PROBLEM: see lines above. If just deployed, wait a minute and run with -Check.'; exit 1 }

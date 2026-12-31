# Merges changes made on other machines (this release clone) back into the main source folder.
# Run on the MAIN machine before build_release.ps1 ("合并工作方法" / "发布工作方法"):
#   .\merge_pending.ps1 -Source <data repo>\10_knowledge\ai_agents\my_working_style          # dry run: what would happen
#   .\merge_pending.ps1 -Source <...> -Apply                                                  # copy safe changes
# Three-way rule per file changed since the last release tag v<VERSION> (base):
#   source == base  -> source untouched since the release: copy the release version (safe)
#   source == release -> already merged
#   otherwise       -> CONFLICT: listed with a diff hint, never overwritten; merge by hand
# New files (e.g. a new skill such as skills/rime-ime) are copied when missing in the source.
# Release-only files (VERSION, CHANGELOG.md, pending_changes.md) are never copied.
param([Parameter(Mandatory)][string]$Source, [switch]$Apply, [switch]$NoPull)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$utf8 = New-Object System.Text.UTF8Encoding($false)
if (-not (Test-Path (Join-Path $Source 'profile.md'))) { throw "No profile.md in -Source '$Source'." }
if (Test-Path (Join-Path $Source 'VERSION')) { throw "-Source '$Source' has a VERSION file: that is a release folder, not the main source." }

if (-not $NoPull) { git -C $here pull --ff-only | Out-Host }
$version = ([IO.File]::ReadAllText((Join-Path $here 'VERSION'), $utf8)).Trim()
$tag = "v$version"
git -C $here rev-parse -q --verify "refs/tags/$tag" | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Tag $tag not found in $here (run git fetch --tags)." }

function Norm([string]$s) { if ($null -eq $s) { return $null }; ($s -replace "`r`n", "`n").TrimEnd() }
function AtTag([string]$rel) {
    $out = git -C $here show "${tag}:$rel" 2>$null
    if ($LASTEXITCODE -ne 0) { return $null }
    ($out -join "`n")
}

$skip = @('VERSION', 'CHANGELOG.md', 'pending_changes.md', '.gitignore')
# Release name -> source name where they differ (see $files in build_release.ps1)
$srcName = @{ 'README.md' = 'release_README.md' }
$changed = git -C $here diff --name-only $tag HEAD
$changed += git -C $here ls-files --others --exclude-standard
$changed += git -C $here diff --name-only
$changed = $changed | Where-Object { $_ -and ($skip -notcontains $_) } | Sort-Object -Unique

$copied = 0; $conflicts = @()
foreach ($rel in $changed) {
    $relWin = $rel -replace '/', '\'
    $rFile = Join-Path $here $relWin
    $sFile = Join-Path $Source $(if ($srcName.ContainsKey($rel)) { $srcName[$rel] } else { $relWin })
    if (-not (Test-Path $rFile)) { Write-Host "DELETED in release (not applied, decide by hand): $rel"; continue }
    $release = Norm ([IO.File]::ReadAllText($rFile, $utf8))
    $src = if (Test-Path $sFile) { Norm ([IO.File]::ReadAllText($sFile, $utf8)) } else { $null }
    $base = Norm (AtTag $rel)
    if ($src -eq $release) { Write-Host "already merged : $rel"; continue }
    if ($null -eq $src -or $src -eq $base) {
        $why = if ($null -eq $src) { 'new' } else { 'changed on other machine' }
        if ($Apply) {
            New-Item -ItemType Directory -Force (Split-Path -Parent $sFile) | Out-Null
            Copy-Item $rFile $sFile -Force
            Write-Host "copied ($why) : $rel"
        } else { Write-Host "would copy ($why) : $rel" }
        $copied++
        continue
    }
    $conflicts += $rel
    Write-Host "CONFLICT (changed in source and on other machine) : $rel"
}

$pending = Get-Content (Join-Path $here 'pending_changes.md') -Encoding utf8 | Where-Object { $_ -match '^- \d{4}-\d{2}-\d{2} \|' }
Write-Host ''
Write-Host ("{0} file(s) {1}, {2} conflict(s), {3} pending rule line(s)." -f $copied, $(if ($Apply) { 'copied' } else { 'would be copied (dry run; add -Apply)' }), $conflicts.Count, @($pending).Count)
foreach ($c in $conflicts) { Write-Host "  merge by hand: git -C `"$here`" diff $tag HEAD -- $c   (then edit $Source\$($c -replace '/', '\'))" }
if ($pending) { Write-Host 'Pending rules (check each is in the source after merging):'; $pending | ForEach-Object { Write-Host "  $_" } }
if ($Apply -and -not $conflicts) { Write-Host 'Next: merge the pending rules, delete the merged lines in this pending_changes.md, commit the source, then build_release.ps1.' }

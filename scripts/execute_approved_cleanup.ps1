[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)]
    [string]$RepositoryRoot,
    [Parameter(Mandatory = $true)]
    [string]$WorkspaceRoot,
    [Parameter(Mandatory = $true)]
    [string]$OutputCsv
)

$ErrorActionPreference = 'Stop'
$repo = [IO.Path]::GetFullPath($RepositoryRoot).TrimEnd('\\')
$workspace = [IO.Path]::GetFullPath($WorkspaceRoot).TrimEnd('\\')

$targets = @(
    @{ Path = Join-Path $repo 'node_modules'; Root = $repo; Category = 'dependency_cache' },
    @{ Path = Join-Path $repo '.pnpm-store'; Root = $repo; Category = 'package_cache' },
    @{ Path = Join-Path $repo '.pytest_cache'; Root = $repo; Category = 'test_cache' },
    @{ Path = Join-Path $repo '.presentation-build'; Root = $repo; Category = 'build_cache' },
    @{ Path = Join-Path $repo '晋级之路\Final_Product\05_演示系统\temp\env'; Root = $repo; Category = 'temporary_virtualenv' },
    @{ Path = Join-Path $workspace '.review-runtime'; Root = $workspace; Category = 'review_runtime' },
    @{ Path = Join-Path $workspace '.pnpm-store'; Root = $workspace; Category = 'package_cache' }
)

function Get-TreeSize([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return 0 }
    $sum = (Get-ChildItem -LiteralPath $Path -Recurse -File -Force -ErrorAction SilentlyContinue |
        Measure-Object -Property Length -Sum).Sum
    if ($null -eq $sum) { return 0 }
    return [int64]$sum
}

$rows = foreach ($target in $targets) {
    $resolvedTarget = [IO.Path]::GetFullPath($target.Path).TrimEnd('\\')
    $resolvedRoot = [IO.Path]::GetFullPath($target.Root).TrimEnd('\\')
    $prefix = $resolvedRoot + [IO.Path]::DirectorySeparatorChar
    if (-not $resolvedTarget.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "拒绝越界清理：$resolvedTarget 不在 $resolvedRoot 内"
    }
    $existed = Test-Path -LiteralPath $resolvedTarget
    $before = Get-TreeSize $resolvedTarget
    $status = if (-not $existed) { 'already_absent' } else { 'skipped' }
    if ($existed -and $PSCmdlet.ShouldProcess($resolvedTarget, 'Remove approved regenerable cache')) {
        try {
            Remove-Item -LiteralPath $resolvedTarget -Recurse -Force -ErrorAction Stop
            $status = if (Test-Path -LiteralPath $resolvedTarget) { 'failed' } else { 'deleted' }
        }
        catch {
            $status = 'failed: ' + $_.Exception.Message
        }
    }
    [pscustomobject]@{
        path = $resolvedTarget
        category = $target.Category
        size_bytes_before = $before
        status = $status
        deleted_at = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss K')
        recoverability = 'regenerate_from_repository_or_frozen_package'
    }
}

$parent = Split-Path -Parent $OutputCsv
New-Item -ItemType Directory -Force -Path $parent | Out-Null
$rows | Export-Csv -LiteralPath $OutputCsv -NoTypeInformation -Encoding utf8
$rows

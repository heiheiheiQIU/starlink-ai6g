[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,

    [Parameter(Mandatory = $false)]
    [string]$ProjectRoot = 'D:\AI Agent\Codex\Codex-WorkSpace\AAA_Competitions_26_27\Global_AI_Algorithm_Competition_6G',

    [Parameter(Mandatory = $false)]
    [string]$OutputDir = (Join-Path (Resolve-Path (Join-Path $PSScriptRoot '..')).Path 'archive\project_closeout\manifests')
)

$ErrorActionPreference = 'Stop'

function Resolve-ExistingRoot {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path -PathType Container)) {
        throw "Root directory does not exist: $Path"
    }
    return (Resolve-Path -LiteralPath $Path).Path.TrimEnd('\')
}

function Test-WithinRoot {
    param([string]$Path, [string[]]$Roots)
    $full = [System.IO.Path]::GetFullPath($Path).TrimEnd('\')
    foreach ($root in $Roots) {
        $rootFull = [System.IO.Path]::GetFullPath($root).TrimEnd('\')
        if ($full -eq $rootFull -or $full.StartsWith($rootFull + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
            return $true
        }
    }
    return $false
}

function Get-PathStats {
    param(
        [string]$Path,
        [string]$Category,
        [string]$Action,
        [string]$Reason,
        [string]$Recoverability,
        [string]$Status,
        [string[]]$AllowedRoots
    )

    $resolved = (Resolve-Path -LiteralPath $Path).Path
    if (-not (Test-WithinRoot -Path $resolved -Roots $AllowedRoots)) {
        throw "Refusing to inventory path outside declared roots: $resolved"
    }
    $files = @(Get-ChildItem -LiteralPath $resolved -Recurse -File -Force -ErrorAction SilentlyContinue)
    $sum = ($files | Measure-Object -Property Length -Sum).Sum
    if ($null -eq $sum) { $sum = 0 }
    [pscustomobject][ordered]@{
        path           = $resolved
        category       = $Category
        file_count     = $files.Count
        size_bytes     = [int64]$sum
        action         = $Action
        reason         = $Reason
        recoverability = $Recoverability
        status         = $Status
    }
}

$RepoRoot = Resolve-ExistingRoot -Path $RepoRoot
$ProjectRoot = Resolve-ExistingRoot -Path $ProjectRoot
$allowedRoots = @($RepoRoot, $ProjectRoot)
New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null

$inventory = @()
foreach ($rootSpec in @(
    @{ Path = $RepoRoot; Category = 'repo_top_level' },
    @{ Path = $ProjectRoot; Category = 'project_top_level' }
)) {
    foreach ($item in Get-ChildItem -LiteralPath $rootSpec.Path -Directory -Force | Sort-Object Name) {
        $inventory += Get-PathStats -Path $item.FullName -Category $rootSpec.Category -Action 'retain_or_review' -Reason 'Top-level inventory for closeout decision' -Recoverability 'not_applicable' -Status 'inventoried' -AllowedRoots $allowedRoots
    }
}

$candidateSpecs = @(
    @{ Root = $RepoRoot; Relative = 'node_modules'; Category = 'dependency_cache'; Action = 'delete'; Reason = 'Regenerated from lockfile'; Recoverability = 'pnpm install'; Status = 'approved_regenerable' },
    @{ Root = $RepoRoot; Relative = '.pnpm-store'; Category = 'package_cache'; Action = 'delete'; Reason = 'Local package cache'; Recoverability = 'pnpm install'; Status = 'approved_regenerable' },
    @{ Root = $RepoRoot; Relative = '.pytest_cache'; Category = 'test_cache'; Action = 'delete'; Reason = 'Pytest cache only'; Recoverability = 'pytest'; Status = 'approved_regenerable' },
    @{ Root = $RepoRoot; Relative = '.presentation-build'; Category = 'build_cache'; Action = 'delete'; Reason = 'Empty or generated presentation build directory'; Recoverability = 'rerun presentation build'; Status = 'approved_regenerable' },
    @{ Root = $RepoRoot; Relative = '晋级之路\Final_Product\05_演示系统\temp\env'; Category = 'temporary_virtualenv'; Action = 'delete'; Reason = 'Acceptance virtual environment is reproducible from the frozen offline package'; Recoverability = 'run accept.py in a fresh extraction'; Status = 'approved_regenerable' },
    @{ Root = $RepoRoot; Relative = '.qa'; Category = 'qa_artifacts'; Action = 'review'; Reason = 'May contain unique visual QA evidence'; Recoverability = 'partially regenerable'; Status = 'manual_review_required' },
    @{ Root = $ProjectRoot; Relative = '.review-runtime'; Category = 'review_runtime'; Action = 'delete'; Reason = 'Generated review runtime'; Recoverability = 'rerun environment setup'; Status = 'approved_regenerable' },
    @{ Root = $ProjectRoot; Relative = '.pnpm-store'; Category = 'package_cache'; Action = 'delete'; Reason = 'Local package cache'; Recoverability = 'pnpm install'; Status = 'approved_regenerable' },
    @{ Root = $ProjectRoot; Relative = 'review_worktrees'; Category = 'git_worktrees'; Action = 'review'; Reason = 'Must verify merged state and unique uncommitted files before removal'; Recoverability = 'git history only after verification'; Status = 'manual_review_required' },
    @{ Root = $ProjectRoot; Relative = 'tmp'; Category = 'temporary_and_handoff'; Action = 'review'; Reason = 'Contains temporary files and imported handoffs with possible unique evidence'; Recoverability = 'unknown'; Status = 'manual_review_required' },
    @{ Root = $ProjectRoot; Relative = '交付包'; Category = 'delivery_duplicates'; Action = 'review'; Reason = 'Large historical delivery collection; compare hashes with Final_Product'; Recoverability = 'retain unique packages only'; Status = 'manual_review_required' },
    @{ Root = $ProjectRoot; Relative = '星地智调'; Category = 'legacy_workspace'; Action = 'review'; Reason = 'Legacy workspace may contain source not present in the canonical repository'; Recoverability = 'unknown'; Status = 'manual_review_required' }
)

$candidates = @()
foreach ($spec in $candidateSpecs) {
    $path = Join-Path $spec.Root $spec.Relative
    if (Test-Path -LiteralPath $path) {
        $candidates += Get-PathStats -Path $path -Category $spec.Category -Action $spec.Action -Reason $spec.Reason -Recoverability $spec.Recoverability -Status $spec.Status -AllowedRoots $allowedRoots
    }
}

$inventoryPath = Join-Path $OutputDir 'workspace_inventory.csv'
$candidatePath = Join-Path $OutputDir 'cleanup_candidates.csv'
$inventory | Export-Csv -LiteralPath $inventoryPath -NoTypeInformation -Encoding UTF8
$candidates | Export-Csv -LiteralPath $candidatePath -NoTypeInformation -Encoding UTF8

Write-Output "INVENTORY=$inventoryPath"
Write-Output "CANDIDATES=$candidatePath"
Write-Output "INVENTORY_ROWS=$($inventory.Count)"
Write-Output "CANDIDATE_ROWS=$($candidates.Count)"

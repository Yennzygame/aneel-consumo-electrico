<#
.SYNOPSIS
    Reproduces the full pipeline of the ANEEL / IND2622 project.

.DESCRIPTION
    Runs, in order:
      1. Unit x month panel, matrices and features        (~1 min)
      2. Design of experiments with 504 runs + MLflow (~3-4 min)
      3. Final model, archetypes, tests and 13 figures    (~1 min)
      4. Captive / free / GD market context         (~1.5 min)

    The steps are idempotent: they reuse existing artifacts.
    With -Force, everything is recalculated.

.PARAMETER Force
    Forces recalculation of all artifacts.

.PARAMETER Quick
    Runs a reduced DoE (useful for testing the environment). Does not overwrite
    the full results unless combined with -Force.

.PARAMETER WithNotebooks
    Also runs the 5 notebooks end to end (~10-15 min).

.EXAMPLE
    .\run_all.ps1

.EXAMPLE
    .\run_all.ps1 -Force -WithNotebooks
#>
[CmdletBinding()]
param(
    [switch]$Force,
    [switch]$Quick,
    [switch]$WithNotebooks
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

function Invoke-Paso {
    param(
        [string]$Nombre,
        [string[]]$Argumentos
    )

    Write-Host ""
    Write-Host "==============================================================" -ForegroundColor Cyan
    Write-Host "  $Nombre" -ForegroundColor Cyan
    Write-Host "==============================================================" -ForegroundColor Cyan

    $inicio = Get-Date
    & python @Argumentos
    if ($LASTEXITCODE -ne 0) {
        throw "El paso '$Nombre' fallo con codigo $LASTEXITCODE."
    }
    $min = ((Get-Date) - $inicio).TotalMinutes
    Write-Host ("  OK - {0:N1} min" -f $min) -ForegroundColor Green
}

Write-Host "Proyecto: $root"
Write-Host ("Python:   " + (& python --version 2>&1))

if (-not (Test-Path "data\raw")) {
    throw "No existe data\raw. Copiar alli los 6 CSV anuales del SAMP de ANEEL."
}

$csv = @(Get-ChildItem "data\raw\*.csv" -ErrorAction SilentlyContinue)
if ($csv.Count -eq 0) {
    throw "data\raw no contiene CSV. Descargar los archivos samp-<anio>.csv de ANEEL/SAMP."
}
Write-Host ("CSV crudos detectados: " + $csv.Count)

$panelArgs = @("-m", "src.aneel_pipeline", "--step", "all")
if ($Force) { $panelArgs += "--force" }

$doeArgs = @("-m", "src.doe")
if ($Quick) { $doeArgs += "--quick" } else { $doeArgs += "--full" }
if ($Force) { $doeArgs += "--force" }

$secuencia = @(
    @{ Nombre = "1/4 - Panel, matrices y features";      Args = $panelArgs },
    @{ Nombre = "2/4 - Diseno de experimentos (DoE)";    Args = $doeArgs },
    @{ Nombre = "3/4 - Modelo final y figuras";          Args = @("-m", "src.select_final", "--auto") },
    @{ Nombre = "4/4 - Contexto de mercado";             Args = @("-m", "src.analisis_mercado") }
)

$t0 = Get-Date
foreach ($p in $secuencia) {
    Invoke-Paso -Nombre $p.Nombre -Argumentos $p.Args
}

if ($WithNotebooks) {
    $notebooks = Get-ChildItem "notebooks\*.ipynb" | Sort-Object Name
    foreach ($nb in $notebooks) {
        Invoke-Paso -Nombre ("Notebook: " + $nb.Name) -Argumentos @(
            "-m", "nbconvert",
            "--to", "notebook",
            "--execute", "--inplace",
            "--ExecutePreprocessor.timeout=900",
            $nb.FullName
        )
    }

    $htmlArgs = @("-m", "nbconvert", "--to", "html", "--output-dir", "reports\html")
    $htmlArgs += $notebooks.FullName
    Invoke-Paso -Nombre "Export HTML de notebooks" -Argumentos $htmlArgs
}

$total = ((Get-Date) - $t0).TotalMinutes
Write-Host ""
Write-Host "==============================================================" -ForegroundColor Green
Write-Host ("  Pipeline completo - {0:N1} min" -f $total) -ForegroundColor Green
Write-Host "==============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Artefactos principales:"
Write-Host "  reports\tables\final_resumen.json"
Write-Host "  reports\tables\doe_resultados.csv"
Write-Host "  reports\figures\*.png"
Write-Host "  mlflow.db"
Write-Host ""
Write-Host "Para ver MLflow:"
Write-Host "  mlflow ui --backend-store-uri sqlite:///mlflow.db"

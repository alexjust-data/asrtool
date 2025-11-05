# Script de procesamiento masivo de videos
# Transcribe múltiples videos y lanza estructuración en paralelo

param(
    [Parameter(Mandatory=$true)]
    [string]$BaseDir,
    [Parameter(Mandatory=$false)]
    [string]$Language = "es",
    [Parameter(Mandatory=$false)]
    [string]$ProjectName = "SersanSystems",
    [Parameter(Mandatory=$false)]
    [switch]$SkipStructure  # Si se activa, no ejecuta la estructuración
)

$ToolDir = "C:\Users\AlexJ\Desktop\01_tools\asrtool"
$PythonExe = "$ToolDir\asrtool_env\Scripts\python.exe"
$TranscribeScript = "$ToolDir\scripts\transcribe_safe.py"
$StructureScript = "$ToolDir\scripts\structure_local.py"

# Buscar todos los videos
$VideoExtensions = @("*.mkv", "*.mp4", "*.avi", "*.mov")
$AllVideos = @()

foreach ($ext in $VideoExtensions) {
    $AllVideos += Get-ChildItem -Path $BaseDir -Filter $ext -Recurse
}

if ($AllVideos.Count -eq 0) {
    Write-Host "No se encontraron videos en: $BaseDir" -ForegroundColor Red
    exit 1
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  PROCESAMIENTO MASIVO DE VIDEOS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Videos encontrados: $($AllVideos.Count)" -ForegroundColor Yellow
Write-Host "Proyecto: $ProjectName" -ForegroundColor Yellow
Write-Host "Idioma: $Language" -ForegroundColor Yellow
Write-Host ""

$ProcessedCount = 0
$FailedCount = 0
$StructureJobs = @()

foreach ($Video in $AllVideos) {
    $VideoPath = $Video.FullName
    $VideoDir = $Video.DirectoryName
    $VideoName = $Video.BaseName

    Write-Host "----------------------------------------" -ForegroundColor Gray
    Write-Host "[$($ProcessedCount + 1)/$($AllVideos.Count)] Procesando: $($Video.Name)" -ForegroundColor Cyan
    Write-Host "----------------------------------------" -ForegroundColor Gray

    # Verificar si ya está procesado (existe JSON)
    $ExpectedJson = Join-Path $VideoDir "transcripts\$VideoName.json"
    if (Test-Path $ExpectedJson) {
        Write-Host "  SALTADO: Ya existe transcripción" -ForegroundColor Yellow
        $ProcessedCount++

        # Si existe JSON pero no existe structured.md, lanzar estructuración
        $ExpectedStructured = Join-Path $VideoDir "transcripts\$VideoName.structured.md"
        if (-not (Test-Path $ExpectedStructured) -and -not $SkipStructure) {
            Write-Host "  Lanzando estructuración en segundo plano..." -ForegroundColor Magenta
            $Job = Start-Job -ScriptBlock {
                param($PythonExe, $StructureScript, $JsonPath)
                & $PythonExe $StructureScript $JsonPath
            } -ArgumentList $PythonExe, $StructureScript, $ExpectedJson
            $StructureJobs += @{Job = $Job; Video = $Video.Name}
        }

        continue
    }

    # Configurar OUTPUTS_DIR para este video
    $env:OUTPUTS_DIR = $VideoDir

    # Transcribir video
    Write-Host "  [1/2] Transcribiendo..." -ForegroundColor Green
    try {
        & $PythonExe $TranscribeScript $VideoPath $Language $ProjectName

        if ($LASTEXITCODE -ne 0) {
            throw "Error en transcripción (exit code: $LASTEXITCODE)"
        }

        Write-Host "  OK: Transcripción completada" -ForegroundColor Green
        $ProcessedCount++

        # Lanzar estructuración en segundo plano (si no está desactivado)
        if (-not $SkipStructure) {
            Write-Host "  [2/2] Lanzando estructuración en segundo plano..." -ForegroundColor Magenta

            $Job = Start-Job -ScriptBlock {
                param($PythonExe, $StructureScript, $JsonPath)
                & $PythonExe $StructureScript $JsonPath
            } -ArgumentList $PythonExe, $StructureScript, $ExpectedJson

            $StructureJobs += @{Job = $Job; Video = $Video.Name}
            Write-Host "  OK: Estructuración iniciada (Job ID: $($Job.Id))" -ForegroundColor Magenta
        }

    } catch {
        Write-Host "  ERROR: $($_.Exception.Message)" -ForegroundColor Red
        $FailedCount++
    }

    Write-Host ""
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  RESUMEN DE TRANSCRIPCIONES" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Videos procesados: $ProcessedCount" -ForegroundColor Green
Write-Host "Videos fallidos: $FailedCount" -ForegroundColor Red
Write-Host "Estructuraciones en curso: $($StructureJobs.Count)" -ForegroundColor Magenta
Write-Host ""

if ($StructureJobs.Count -gt 0) {
    Write-Host "Esperando a que terminen las estructuraciones..." -ForegroundColor Yellow
    Write-Host "(Puedes cancelar con Ctrl+C, los Jobs seguirán corriendo)" -ForegroundColor Gray
    Write-Host ""

    foreach ($JobInfo in $StructureJobs) {
        $Job = $JobInfo.Job
        $VideoName = $JobInfo.Video

        Write-Host "  Esperando: $VideoName (Job $($Job.Id))..." -ForegroundColor Yellow
        $Job | Wait-Job | Out-Null

        if ($Job.State -eq "Completed") {
            Write-Host "    OK: Estructuración completada" -ForegroundColor Green
        } else {
            Write-Host "    ERROR: Falló la estructuración" -ForegroundColor Red
            Receive-Job -Job $Job
        }

        Remove-Job -Job $Job
    }

    Write-Host ""
    Write-Host "Todas las estructuraciones completadas!" -ForegroundColor Green
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  PROCESAMIENTO COMPLETADO" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

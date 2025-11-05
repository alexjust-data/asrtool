# Script de procesamiento masivo de videos
# Procesa todos los videos recursivamente en una carpeta base

param(
    [Parameter(Mandatory=$true)]
    [string]$BaseDir,

    [Parameter(Mandatory=$false)]
    [string]$Language = "es",

    [Parameter(Mandatory=$false)]
    [string]$FilePattern = "*.mkv,*.mp4,*.avi,*.mov",

    [Parameter(Mandatory=$false)]
    [string]$ProjectName = $null
)

# Configuración
$ToolDir = "C:\Users\AlexJ\Desktop\01_tools\asrtool"
$TranscribeScript = "$ToolDir\transcribe.py"
$PythonExe = "$ToolDir\asrtool_env\Scripts\python.exe"

# Verificar que existe el directorio base
if (-not (Test-Path $BaseDir)) {
    Write-Host "ERROR: El directorio $BaseDir no existe" -ForegroundColor Red
    exit 1
}

# Obtener todos los videos
$extensions = $FilePattern.Split(',')
$videos = @()
foreach ($ext in $extensions) {
    $videos += Get-ChildItem -Path $BaseDir -Recurse -Filter $ext.Trim()
}

if ($videos.Count -eq 0) {
    Write-Host "No se encontraron videos en $BaseDir" -ForegroundColor Yellow
    exit 0
}

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "PROCESAMIENTO MASIVO DE VIDEOS" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Directorio base: $BaseDir"
Write-Host "Idioma: $Language"
if ($ProjectName) {
    Write-Host "Proyecto: $ProjectName" -ForegroundColor Green
}
Write-Host "Videos encontrados: $($videos.Count)"
Write-Host ""

# Contador
$current = 0
$successful = 0
$failed = 0
$skipped = 0

foreach ($video in $videos) {
    $current++
    $videoPath = $video.FullName
    $videoDir = $video.DirectoryName
    $videoName = $video.Name

    Write-Host "[$current/$($videos.Count)] Procesando: $videoName" -ForegroundColor Yellow
    Write-Host "  Directorio: $videoDir"

    # Verificar si ya fue procesado (existe .srt)
    $srtFile = [System.IO.Path]::ChangeExtension($videoPath, ".srt")
    if (Test-Path $srtFile) {
        Write-Host "  OMITIDO: Ya existe transcripción" -ForegroundColor Gray
        $skipped++
        Write-Host ""
        continue
    }

    # Configurar OUTPUTS_DIR para este video
    $env:OUTPUTS_DIR = $videoDir

    # Ejecutar transcripción
    Write-Host "  Iniciando transcripción..." -ForegroundColor Green
    $startTime = Get-Date

    try {
        # Ejecutar con o sin proyecto
        if ($ProjectName) {
            & $PythonExe $TranscribeScript $videoPath $Language $ProjectName
        } else {
            & $PythonExe $TranscribeScript $videoPath $Language
        }

        if ($LASTEXITCODE -eq 0) {
            $endTime = Get-Date
            $duration = $endTime - $startTime
            Write-Host "  COMPLETADO en $($duration.ToString('hh\:mm\:ss'))" -ForegroundColor Green
            $successful++
        } else {
            Write-Host "  ERROR: El proceso falló (código $LASTEXITCODE)" -ForegroundColor Red
            $failed++
        }
    }
    catch {
        Write-Host "  ERROR: $($_.Exception.Message)" -ForegroundColor Red
        $failed++
    }

    Write-Host ""
}

# Resumen final
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "RESUMEN DEL PROCESAMIENTO" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Total de videos: $($videos.Count)"
Write-Host "Exitosos: $successful" -ForegroundColor Green
Write-Host "Fallidos: $failed" -ForegroundColor Red
Write-Host "Omitidos: $skipped" -ForegroundColor Gray
Write-Host "=====================================" -ForegroundColor Cyan

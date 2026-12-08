# Coletar fontes para continuar a auditoria H10
$ErrorActionPreference = "Stop"
$Root = "C:\EXPVIDA"
$Dest = Join-Path $Root "PACOTE_FONTES_H10"
$Zip = Join-Path $Root "PACOTE_FONTES_H10.zip"

if (-not (Test-Path $Root)) {
    throw "Pasta do projeto não encontrada: $Root"
}

if (Test-Path $Dest) { Remove-Item $Dest -Recurse -Force }
New-Item -ItemType Directory -Path $Dest | Out-Null

$Required = @(
    "BRASIL_taxas_por_idade.csv",
    "CAUSAS_OBITOS_2015_2019_V2.csv",
    "CAUSAS_OBITOS_OUTROS_PERIODOS_V2.csv",
    "divergencia_modelo.py"
)

$Found = @()
$Missing = @()

foreach ($Name in $Required) {
    $Matches = Get-ChildItem -Path $Root -Recurse -File -Filter $Name -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -notlike "$Dest*" -and $_.FullName -notlike "$Root\PACOTE_CONTINUIDADE_H10*" }

    if ($Matches.Count -gt 0) {
        foreach ($File in $Matches) {
            $Relative = $File.FullName.Substring($Root.Length).TrimStart('\')
            $Target = Join-Path $Dest $Relative
            $TargetDir = Split-Path $Target -Parent
            New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
            Copy-Item -LiteralPath $File.FullName -Destination $Target -Force
            $Found += [PSCustomObject]@{Arquivo=$Name; Origem=$File.FullName; Bytes=$File.Length}
        }
    } else {
        $Missing += $Name
    }
}

# Procura o manuscrito atual sem copiar pacotes de auditoria antigos.
$Docs = Get-ChildItem -Path $Root -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object {
        $_.Extension.ToLower() -in @(".docx", ".doc", ".pdf", ".md", ".txt") -and
        $_.BaseName -match "(?i)H10|MANUSCRITO|ARTIGO" -and
        $_.FullName -notlike "$Dest*" -and
        $_.FullName -notlike "$Root\PACOTE_CONTINUIDADE_H10*" -and
        $_.FullName -notlike "$Root\PACOTE_FONTES_H10*"
    }

foreach ($File in $Docs) {
    $Relative = $File.FullName.Substring($Root.Length).TrimStart('\')
    $Target = Join-Path $Dest $Relative
    $TargetDir = Split-Path $Target -Parent
    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
    Copy-Item -LiteralPath $File.FullName -Destination $Target -Force
}

$Log = Join-Path $Dest "LOG_COLETA_FONTES_H10.txt"
@(
    "COLETA DE FONTES H10"
    "Data: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
    "Projeto: $Root"
    ""
    "ARQUIVOS OBRIGATORIOS ENCONTRADOS:"
    ($Found | Format-Table -AutoSize | Out-String)
    "ARQUIVOS OBRIGATORIOS AUSENTES:"
    $(if ($Missing.Count -eq 0) { "Nenhum" } else { $Missing -join "`r`n" })
    ""
    "MANUSCRITOS/DOCUMENTOS ENCONTRADOS: $($Docs.Count)"
    ($Docs | ForEach-Object { $_.FullName })
) | Set-Content -LiteralPath $Log -Encoding UTF8

if (Test-Path $Zip) { Remove-Item $Zip -Force }
Compress-Archive -Path (Join-Path $Dest "*") -DestinationPath $Zip -CompressionLevel Optimal

Write-Host ""
Write-Host "Coleta concluida."
Write-Host "Fontes obrigatorias encontradas: $($Found.Count) de $($Required.Count)"
Write-Host "Documentos/manuscritos encontrados: $($Docs.Count)"
if ($Missing.Count -gt 0) {
    Write-Host "ATENCAO - ausentes: $($Missing -join ', ')" -ForegroundColor Yellow
}
Write-Host "ZIP para anexar aqui: $Zip"
Write-Host "Log: $Log"

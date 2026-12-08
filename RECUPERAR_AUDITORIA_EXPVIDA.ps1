$ErrorActionPreference = 'Continue'
$Root = 'C:\EXPVIDA'
$Dest = Join-Path $Root 'PACOTE_CONTINUIDADE_H10'
$Log = Join-Path $Dest 'LOG_RECUPERACAO.txt'

if (-not (Test-Path -LiteralPath $Root)) {
    Write-Error "Pasta não encontrada: $Root"
    exit 2
}
New-Item -ItemType Directory -Path $Dest -Force | Out-Null
"RECUPERAÇÃO EXPVIDA - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Set-Content -LiteralPath $Log -Encoding UTF8
"Origem: $Root`r`nDestino: $Dest`r`n" | Add-Content -LiteralPath $Log -Encoding UTF8

$Names = @(
  'h10_independente.py',
  'testes_h10_auditoria.py',
  'analises_auditoria.py',
  'h10_shapley.py',
  'H10_RESULTADOS_V2.csv',
  'H10_DIAGNOSTICOS_V2.csv',
  'ARTIGO_TABELA1_H10*',
  '*H10*.docx',
  '*H10*.pdf',
  '*H10*.md',
  '*H10*.txt'
)
$Found = @{}
foreach ($Pattern in $Names) {
    Get-ChildItem -LiteralPath $Root -Filter $Pattern -File -Recurse -ErrorAction SilentlyContinue |
      Where-Object { $_.FullName -notlike "$Dest*" } |
      ForEach-Object {
        if (-not $Found.ContainsKey($_.FullName)) { $Found[$_.FullName] = $_ }
      }
}

$Copied = 0
foreach ($File in $Found.Values) {
    $Relative = $File.FullName.Substring($Root.Length).TrimStart('\')
    $Target = Join-Path $Dest $Relative
    $TargetDir = Split-Path -Parent $Target
    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
    if (-not (Test-Path -LiteralPath $Target)) {
        Copy-Item -LiteralPath $File.FullName -Destination $Target
        "COPIADO | $Relative | $($File.Length) bytes" | Add-Content -LiteralPath $Log -Encoding UTF8
        $Copied++
    } else {
        "IGNORADO (já existe no destino) | $Relative" | Add-Content -LiteralPath $Log -Encoding UTF8
    }
}

$Missing = @()
foreach ($Required in @('h10_independente.py','testes_h10_auditoria.py','analises_auditoria.py','H10_RESULTADOS_V2.csv','H10_DIAGNOSTICOS_V2.csv')) {
    $Match = Get-ChildItem -LiteralPath $Dest -Filter $Required -File -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $Match) { $Missing += $Required }
}
"`r`nTOTAL COPIADO NESTA EXECUÇÃO: $Copied" | Add-Content -LiteralPath $Log -Encoding UTF8
if ($Missing.Count -gt 0) {
    "ARQUIVOS IMPORTANTES NÃO LOCALIZADOS:" | Add-Content -LiteralPath $Log -Encoding UTF8
    $Missing | ForEach-Object { "FALTANDO | $_" | Add-Content -LiteralPath $Log -Encoding UTF8 }
} else {
    'TODOS OS ARQUIVOS-CHAVE FORAM LOCALIZADOS.' | Add-Content -LiteralPath $Log -Encoding UTF8
}

$Zip = Join-Path $Root 'PACOTE_CONTINUIDADE_H10.zip'
if (Test-Path -LiteralPath $Zip) { Remove-Item -LiteralPath $Zip -Force }
Compress-Archive -Path (Join-Path $Dest '*') -DestinationPath $Zip -CompressionLevel Optimal

Write-Host "`nRecuperação concluída. Arquivos copiados: $Copied" -ForegroundColor Green
Write-Host "ZIP para anexar aqui: $Zip"
Write-Host "Pacote: $Dest"
Write-Host "Log: $Log"
if ($Missing.Count -gt 0) {
    Write-Host "Arquivos-chave ausentes: $($Missing -join ', ')" -ForegroundColor Yellow
} else {
    Write-Host 'Todos os arquivos-chave foram encontrados.' -ForegroundColor Green
}

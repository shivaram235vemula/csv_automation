$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $csvPython = Get-Command python.exe -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notlike '*\Microsoft\WindowsApps\*' } |
        Select-Object -ExpandProperty Source -First 1
    if (-not $csvPython) {
        $csvRuntime = Get-AppxPackage -Name 'OpenAI.CodexPrimaryRuntime*' |
            Sort-Object Version -Descending |
            Select-Object -First 1
        if ($csvRuntime) {
            $csvPython = Join-Path $csvRuntime.InstallLocation 'dependencies\python\python.exe'
        }
    }
    if (-not $csvPython -or -not (Test-Path -LiteralPath $csvPython)) {
        throw 'Python was not found. Install Python 3.9 or newer, then run the README commands.'
    }

    Write-Output 'Prompt: Create a CSV with missing values and duplicates; remove exact duplicates, flag missing values, run it, and test it.'
    & $csvPython clean_csv.py sample.csv --output-dir output
    if ($LASTEXITCODE -ne 0) { throw 'CSV cleanup failed.' }
    & $csvPython -m unittest discover -s . -p 'test_*.py' -v
    if ($LASTEXITCODE -ne 0) { throw 'CSV tests failed.' }
}
finally {
    Pop-Location
}

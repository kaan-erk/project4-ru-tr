param(
    [switch]$Setup,
    [switch]$Diagnostic
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$taskPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
function Invoke-ProjectPython {
    & $taskPython @args
    if ($LASTEXITCODE -ne 0) { throw "Python step failed ($LASTEXITCODE). See the error above." }
}
if ($Setup) {
    if (-not (Test-Path -LiteralPath $taskPython)) {
        $taskBasePython = Get-Command python -ErrorAction SilentlyContinue
        if (-not $taskBasePython) { throw 'Python 3.11/3.12 is required. Create .venv first.' }
        & $taskBasePython.Source -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
    }
    Invoke-ProjectPython -m pip install -r requirements.txt
}
if (-not (Test-Path -LiteralPath $taskPython)) { throw 'Missing .venv. Run with -Setup first.' }
Invoke-ProjectPython -m unittest discover -s tests -v
if ($Diagnostic) {
    $taskInput = 'data/seed_pairs.csv'
    $taskOutput = 'results/diagnostic_seed_all.csv'
    $taskMetrics = 'results/diagnostic_seed_metrics.json'
    $taskPrefix = 'results/diagnostic_judge'
    $taskReport = 'results/DIAGNOSTIC_REPORT.md'
} else {
    Invoke-ProjectPython src/prepare_flores.py --revision 286d1e920e5ad8cf3a5bbbb5baac111d13d082de
    Invoke-ProjectPython src/freeze_sample.py
    $taskInput = 'data/flores/devtest.csv'
    $taskOutput = 'results/translations.csv'
    $taskMetrics = 'results/metrics.json'
    $taskPrefix = 'results/judge'
    $taskReport = 'results/REPORT.md'
}
$taskTranslateArgs = @('src/translate.py', '--input', $taskInput, '--out', $taskOutput,
    '--revision', 'f8d333a098d19b4fd9a8b18f94170487ad3f821d')
if (Test-Path -LiteralPath ($taskOutput + '.run.json')) { $taskTranslateArgs += '--resume' }
Invoke-ProjectPython @taskTranslateArgs
Invoke-ProjectPython src/evaluate.py --input $taskOutput --out $taskMetrics
$taskJudgeSuffixes = @('_round1.csv', '_round2.csv', '_round3.csv', '_human_blind.csv', '_secret_mapping.csv', '_protocol.json', '_sample_translations.csv')
$taskExisting = @($taskJudgeSuffixes | Where-Object { Test-Path -LiteralPath ($taskPrefix + $_) })
if ($taskExisting.Count -eq 0) {
    $taskJudgeArgs = @('src/prepare_judge.py', '--input', $taskOutput, '--out-prefix', $taskPrefix)
    if (-not $Diagnostic) { $taskJudgeArgs += @('--ids-file', 'data/evaluation_sample_ids.json') }
    Invoke-ProjectPython @taskJudgeArgs
} elseif ($taskExisting.Count -ne $taskJudgeSuffixes.Count) {
    throw 'Incomplete judge bundle exists. Preserve votes and inspect before proceeding.'
} else {
    Write-Host 'Preserved existing judge forms and recorded votes.'
}
$taskReportArgs = @('src/report.py', '--translations', $taskOutput, '--metrics', $taskMetrics, '--out', $taskReport)
if ($Diagnostic) { $taskReportArgs += '--diagnostic' }
Invoke-ProjectPython @taskReportArgs
Write-Host "Automatic steps complete. Report: $taskReport"
Write-Host 'Next: independent judge sessions and bilingual human review; see EVALUATION_PROTOCOL.md.'

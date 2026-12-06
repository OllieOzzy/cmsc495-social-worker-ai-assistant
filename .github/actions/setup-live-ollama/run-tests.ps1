# Run the existing live suite with Ollama in the same runner step.
# The finally block stops the server after successful or failed tests.

switch ($env:TEST_SUITE) {
  'smoke' { $pytestArgs = @('tests/llm/test_live_ollama.py', '-v') }
  'quality' { $pytestArgs = @('tests/llm/test_dap_quality.py', '-v', '-s') }
  default { throw "Unknown live Ollama test suite: $env:TEST_SUITE" }
}
if ($env:TEST_SUITE -eq 'quality') {
  $env:DAP_EVALUATION_DIR = 'build/ollama-evaluation'
  $pytestArgs += @('--junitxml=build/ollama-evaluation/pytest-results.xml')
}
$executable = switch ($env:RUNNER_OS) {
  'Linux' { 'ollama/bin/ollama' }
  'Windows' { 'ollama/ollama.exe' }
  'macOS' { 'ollama/ollama' }
}
$ollama = Join-Path $env:RUNNER_TEMP $executable
$serverArgs = @{
  FilePath = $ollama
  ArgumentList = 'serve'
  PassThru = $true
  RedirectStandardOutput = "$env:RUNNER_TEMP/ollama.stdout.log"
  RedirectStandardError = "$env:RUNNER_TEMP/ollama.log"
}
if ($IsWindows) { $serverArgs.WindowStyle = 'Hidden' }

# Keep the server and pytest in the same runner step on every OS.
$server = Start-Process @serverArgs
$ollamaUrl = 'http://127.0.0.1:11434'
try {
  $readyBy = (Get-Date).AddSeconds(30)
  while ($true) {
    if ($server.HasExited) { throw "Ollama exited during startup ($($server.ExitCode))." }
    try {
      Invoke-RestMethod "$ollamaUrl/api/version" -NoProxy `
        -ConnectionTimeoutSeconds 2 -OperationTimeoutSeconds 2 | Out-Null
      break
    } catch {
      if ((Get-Date) -ge $readyBy) { throw }
      Start-Sleep -Milliseconds 500
    }
  }

  # A missing model is expected on a cache miss.
  $PSNativeCommandUseErrorActionPreference = $false
  & $ollama show $env:OLLAMA_MODEL *> $null
  if ($LASTEXITCODE -ne 0) {
    & $ollama pull $env:OLLAMA_MODEL
    if ($LASTEXITCODE -ne 0) { throw 'Ollama could not pull the test model.' }
  }

  # Preload with the app's context size before timing draft generation.
  $preload = @{
    model = $env:OLLAMA_MODEL
    messages = @()
    stream = $false
    keep_alive = '10m'
    options = @{ num_ctx = 8192 }
  } | ConvertTo-Json -Depth 4 -Compress
  # Set both timeouts to allow model loading before the tests start.
  Invoke-RestMethod "$ollamaUrl/api/chat" -NoProxy -Method Post -ContentType 'application/json' `
    -Body $preload -ConnectionTimeoutSeconds 120 -OperationTimeoutSeconds 120 | Out-Null

  python -m pytest @pytestArgs
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
  if (!$server.HasExited) { Stop-Process -InputObject $server -ErrorAction SilentlyContinue }
}

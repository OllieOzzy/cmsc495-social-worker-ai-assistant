# Install the pinned Ollama archive after a workflow cache miss.
# Both smoke and quality jobs use the same release assets and checksums.

$PSNativeCommandUseErrorActionPreference = $true
$ProgressPreference = 'SilentlyContinue'
# Match the official release asset and checksum to the runner OS.
switch ($env:RUNNER_OS) {
  'Linux' {
    $asset = 'ollama-linux-amd64.tar.zst'
    $sha256 = '87bfafb2acbc89b2e6a1be0a9043de6aa75fb450696f86bc426e65fc448f788d'
  }
  'Windows' {
    $asset = 'ollama-windows-amd64.zip'
    $sha256 = '50fcf5ad54277f2fa5d173ebfc93bcb017adbc0c9ef2314daabc96ca9e6aa64e'
  }
  'macOS' {
    $asset = 'ollama-darwin.tgz'
    $sha256 = 'a743717494315da7cd352982b805f6b992d4b4452ca117fd5fbf86c4ee46fca0'
  }
  default { throw "Unsupported Ollama runner OS $env:RUNNER_OS" }
}

$archive = Join-Path $env:RUNNER_TEMP $asset
$url = "https://github.com/ollama/ollama/releases/download/v$env:OLLAMA_VERSION/$asset"
Invoke-WebRequest -Uri $url -OutFile $archive -MaximumRetryCount 3 -RetryIntervalSec 2
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $sha256) {
  throw "The Ollama archive checksum did not match for $asset."
}
$installDir = Join-Path $env:RUNNER_TEMP 'ollama'
New-Item -ItemType Directory -Path $installDir -Force | Out-Null
tar -xf $archive -C $installDir
Remove-Item -LiteralPath $archive

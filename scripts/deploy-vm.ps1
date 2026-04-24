param(
    [string]$VmAlias = "PDF",
    [string]$RemoteDir = "~/pdf-bot"
)

$ErrorActionPreference = "Stop"

function Invoke-External {
    param(
        [Parameter(Mandatory = $true)]
        [scriptblock]$ScriptBlock,
        [Parameter(Mandatory = $true)]
        [string]$ErrorMessage
    )

    & $ScriptBlock
    if ($LASTEXITCODE -ne 0) {
        throw $ErrorMessage
    }
}

$projectRoot = Split-Path -Parent $PSScriptRoot
$requiredPaths = @(
    ".env",
    ".dockerignore",
    "docker-compose.yml",
    "Dockerfile",
    "requirements.txt",
    "README.md",
    "app"
)

foreach ($relativePath in $requiredPaths) {
    $fullPath = Join-Path $projectRoot $relativePath
    if (-not (Test-Path $fullPath)) {
        throw "Missing required path: $relativePath"
    }
}

Write-Host "Preparing remote directory $RemoteDir on $VmAlias"
Invoke-External -ScriptBlock { ssh $VmAlias "mkdir -p $RemoteDir" } -ErrorMessage "Failed to prepare remote directory"

Write-Host "Uploading project files"
Invoke-External -ScriptBlock { scp (Join-Path $projectRoot ".env") "${VmAlias}:${RemoteDir}/.env" } -ErrorMessage "Failed to upload .env"
Invoke-External -ScriptBlock { scp (Join-Path $projectRoot ".dockerignore") "${VmAlias}:${RemoteDir}/.dockerignore" } -ErrorMessage "Failed to upload .dockerignore"
Invoke-External -ScriptBlock { scp (Join-Path $projectRoot "docker-compose.yml") "${VmAlias}:${RemoteDir}/docker-compose.yml" } -ErrorMessage "Failed to upload docker-compose.yml"
Invoke-External -ScriptBlock { scp (Join-Path $projectRoot "Dockerfile") "${VmAlias}:${RemoteDir}/Dockerfile" } -ErrorMessage "Failed to upload Dockerfile"
Invoke-External -ScriptBlock { scp (Join-Path $projectRoot "requirements.txt") "${VmAlias}:${RemoteDir}/requirements.txt" } -ErrorMessage "Failed to upload requirements.txt"
Invoke-External -ScriptBlock { scp (Join-Path $projectRoot "README.md") "${VmAlias}:${RemoteDir}/README.md" } -ErrorMessage "Failed to upload README.md"
Invoke-External -ScriptBlock { scp -r (Join-Path $projectRoot "app") "${VmAlias}:${RemoteDir}/" } -ErrorMessage "Failed to upload app directory"

Write-Host "Starting bot on VM"
Invoke-External -ScriptBlock { ssh $VmAlias "cd $RemoteDir && docker compose up -d --build" } -ErrorMessage "Failed to start Docker Compose on VM"

Write-Host "Deployment complete"
Invoke-External -ScriptBlock { ssh $VmAlias "cd $RemoteDir && docker compose ps && docker compose logs --tail=50 pdf-bot" } -ErrorMessage "Failed to read Docker Compose status on VM"

param(
    [string]$VmAlias = "PDF",
    [string]$RemoteDir = "/opt/pdf-bot"
)

$ErrorActionPreference = "Stop"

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
ssh $VmAlias "mkdir -p $RemoteDir"

Write-Host "Uploading project files"
scp (Join-Path $projectRoot ".env") "${VmAlias}:${RemoteDir}/.env"
scp (Join-Path $projectRoot ".dockerignore") "${VmAlias}:${RemoteDir}/.dockerignore"
scp (Join-Path $projectRoot "docker-compose.yml") "${VmAlias}:${RemoteDir}/docker-compose.yml"
scp (Join-Path $projectRoot "Dockerfile") "${VmAlias}:${RemoteDir}/Dockerfile"
scp (Join-Path $projectRoot "requirements.txt") "${VmAlias}:${RemoteDir}/requirements.txt"
scp (Join-Path $projectRoot "README.md") "${VmAlias}:${RemoteDir}/README.md"
scp -r (Join-Path $projectRoot "app") "${VmAlias}:${RemoteDir}/"

Write-Host "Starting bot on VM"
ssh $VmAlias "cd $RemoteDir && docker compose up -d --build"

Write-Host "Deployment complete"
ssh $VmAlias "cd $RemoteDir && docker compose ps && docker compose logs --tail=50 pdf-bot"

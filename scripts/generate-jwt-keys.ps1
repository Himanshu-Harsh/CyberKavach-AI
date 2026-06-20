$ErrorActionPreference = "Stop"
$secrets = Join-Path $PSScriptRoot "..\secrets"
New-Item -ItemType Directory -Force -Path $secrets | Out-Null
$private = Join-Path $secrets "jwt_private.pem"
$public = Join-Path $secrets "jwt_public.pem"
openssl genrsa -out $private 4096
openssl rsa -in $private -pubout -out $public
Write-Host "Generated RS256 key pair in $secrets"

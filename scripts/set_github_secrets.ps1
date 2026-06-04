param(
    [string]$Repo = "akashkatakam-2004/watchtower"
)

$ErrorActionPreference = "Stop"

function Set-PlainSecret {
    param(
        [string]$Name,
        [string]$Value
    )

    if ([string]::IsNullOrWhiteSpace($Value)) {
        Write-Host "Skipping $Name because it is empty."
        return
    }

    $Value | gh secret set $Name --repo $Repo
}

function Set-FileSecret {
    param(
        [string]$Name,
        [string]$Path
    )

    if (-not (Test-Path $Path)) {
        Write-Host "Skipping $Name because $Path was not found."
        return
    }

    $encoded = [Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path $Path)))
    $encoded | gh secret set $Name --repo $Repo
}

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    throw "GitHub CLI is not installed or not available in PATH."
}

if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        if ($_ -match "^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$") {
            $name = $matches[1]
            $value = $matches[2].Trim()
            if ($name -in @("GROQ_API_KEY", "DISCORD_BOT_TOKEN", "DISCORD_USER_ID")) {
                Set-PlainSecret -Name $name -Value $value
            }
        }
    }
}

Set-FileSecret -Name "GMAIL_TOKEN_B64" -Path "token.pickle"
Set-FileSecret -Name "GMAIL_CREDENTIALS_B64" -Path "credentials.json"

Write-Host "GitHub Secrets update complete for $Repo."

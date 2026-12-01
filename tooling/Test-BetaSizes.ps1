# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
$ErrorActionPreference='Stop'
$fontRoot=Split-Path -Parent $PSScriptRoot
$sessionName='moira-beta-size-'+[guid]::NewGuid().ToString('N').Substring(0,10)
function Query-Sizes([string]$script) {
    $payload=[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($script))
    $answer=(& agent-browser --session $sessionName eval -b $payload --json) | ConvertFrom-Json
    if($LASTEXITCODE -ne 0 -or -not $answer.success){throw 'Chart-size browser query failed'}
    return $answer.data.result
}
try {
    & agent-browser --session $sessionName open ([uri](Join-Path $fontRoot 'build/release/beta-size-review.html')).AbsoluteUri | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Size specimen did not open'}
    & agent-browser --session $sessionName set viewport 1360 1000 | Out-Null
    $proof=Query-Sizes 'window.betaAudit()'
    if($proof.forms -ne 745 -or $proof.failures.Count -ne 0 -or @($proof.fonts | Where-Object {$_.status -ne 'loaded'}).Count){throw 'Four-size all-form rendering failed'}
    $captures=@()
    foreach($index in @(0,90,190,207,230,300,430,550,650,720)) {
        foreach($theme in @('light','dark')) {
            Query-Sizes "document.body.classList.toggle('dark','$theme'==='dark');document.querySelectorAll('tbody tr')[$index].scrollIntoView({block:'start'})" | Out-Null
            $name="build/release/size-$index-$theme.png"
            & agent-browser --session $sessionName screenshot (Join-Path $fontRoot $name) | Out-Null
            if($LASTEXITCODE -ne 0){throw 'Size screenshot failed'}
            $captures+=@{path=$name;sha256=(Get-FileHash -LiteralPath (Join-Path $fontRoot $name) -Algorithm SHA256).Hash.ToLower()}
        }
    }
    $inputs=@('tooling/build_beta_specimen.py','tooling/Test-BetaSizes.ps1','build/release/beta-size-review.html','guide/assets/catalog.json','fonts/MoiraAstro-Regular.ttf','fonts/MoiraAstro-Regular.woff2') | ForEach-Object {[ordered]@{path=$_;sha256=(Get-FileHash -LiteralPath (Join-Path $fontRoot $_) -Algorithm SHA256).Hash.ToLower()}}
    [ordered]@{status='PASS';scope='Chromium WOFF2; all 745 forms at four sizes, with light/dark review captures';proof=$proof;captures=$captures;inputs=$inputs} | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $fontRoot 'build/release/size-checks.json') -Encoding utf8
    Write-Output "PASS: 745 forms / 2,980 size samples with no missing advances or clipped runs; $($proof.userAgent)"
} finally {& agent-browser --session $sessionName close | Out-Null}

# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
param([string]$Executable='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
$ErrorActionPreference='Stop'
$fontRoot=Split-Path -Parent $PSScriptRoot
$reviewRoot=Join-Path $fontRoot 'build/release'
$sessionName='moira-beta-edge-'+[guid]::NewGuid().ToString('N').Substring(0,10)
function Query-Edge([string]$script) {
    $payload=[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($script))
    $answer=(& agent-browser --session $sessionName eval -b $payload --json) | ConvertFrom-Json
    if($LASTEXITCODE -ne 0 -or -not $answer.success){throw 'Edge query failed'}
    return $answer.data.result
}
$inputs=@('guide/index.html','guide/assets/app.js','guide/assets/catalog.js','guide/assets/catalog.json','tooling/guide-audit.js','fonts/MoiraAstro-Regular.ttf','fonts/MoiraAstro-Regular.woff2','build/release/beta-size-review.html') | ForEach-Object {[ordered]@{path=$_;sha256=(Get-FileHash -LiteralPath (Join-Path $fontRoot $_) -Algorithm SHA256).Hash.ToLower()}}
try {
    & agent-browser --session $sessionName --executable-path $Executable open ([uri](Join-Path $fontRoot 'guide/index.html')).AbsoluteUri | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Installed Edge launch failed'}
    & agent-browser --session $sessionName wait --fn 'window.MOIRA_GUIDE && window.MOIRA_GUIDE.ready' | Out-Null
    Query-Edge ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'guide-audit.js'))) | Out-Null
    $runtime=Query-Edge 'navigator.userAgent'
    if($runtime -notmatch 'Edg/'){throw 'The runtime does not identify installed Edge'}
    $proofs=@()
    foreach($format in @('ttf','woff2')) {
        $proof=Query-Edge "(async()=>{await window.MOIRA_GUIDE.setState({selected:'glyph.uni2648',format:'$format',size:18});return window.auditMoiraGuide()})()"
        if(-not $proof.ready -or $proof.bodyOverflow -or @($proof.fonts | Where-Object {$_.status -ne 'loaded'}).Count){throw 'Edge guide rendering failed'}
        $proofs+=@{format=$format;ready=$proof.ready;fonts=$proof.fonts;symbols=$proof.symbols}
    }
    & agent-browser --session $sessionName open ([uri](Join-Path $fontRoot 'build/release/beta-size-review.html')).AbsoluteUri | Out-Null
    & agent-browser --session $sessionName set viewport 1360 1000 | Out-Null
    $sizes=Query-Edge 'window.betaAudit()'
    if($sizes.forms -ne 745 -or $sizes.failures.Count -ne 0 -or @($sizes.fonts | Where-Object {$_.status -ne 'loaded'}).Count){throw 'Edge four-size all-form rendering failed'}
    $captures=@()
    foreach($index in @(0,90,190,300,430,550,650,720)) {
        Query-Edge "document.querySelectorAll('tbody tr')[$index].scrollIntoView({block:'start'})" | Out-Null
        $name="build/release/edge-size-$index.png"
        & agent-browser --session $sessionName screenshot (Join-Path $fontRoot $name) | Out-Null
        if($LASTEXITCODE -ne 0){throw 'Edge screenshot failed'}
        $captures+=@{path=$name;sha256=(Get-FileHash -LiteralPath (Join-Path $fontRoot $name) -Algorithm SHA256).Hash.ToLower()}
    }
    [ordered]@{status='PASS';runtime=$runtime;scope='Installed Edge (Chromium family), both guide containers; all 745 forms at four sizes in WOFF2';guide=$proofs;sizes=$sizes;captures=$captures;inputs=$inputs} | ConvertTo-Json -Depth 25 | Set-Content -LiteralPath (Join-Path $reviewRoot 'edge-checks.json') -Encoding utf8
    Write-Output "PASS: installed Edge; 745 forms / 2,980 measured size samples; both guide font formats; $runtime"
} finally {& agent-browser --session $sessionName close | Out-Null}

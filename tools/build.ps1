# Build the game (Release x64), print errors and the warnings that matter.
# Run from PowerShell, never while a bot is playing (the exe is locked).
$ms = 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\amd64\MSBuild.exe'
$log = "$env:TEMP\nethack-build.log"; $t = Get-Date
& $ms "$PSScriptRoot\..\sys\windows\vs\NetHack.sln" /t:Build /p:Configuration=Release /p:Platform=x64 /m:2 /v:m /nologo *> $log
$rc = $LASTEXITCODE
"exit $rc  $([int]((Get-Date)-$t).TotalSeconds)s  $log"
# C4013 (implicit declaration) crashes the game in Release: never ignore it
Select-String -Path $log -Pattern ': (fatal )?error|warning C4(013|0(24|47|90|02|03)|1(00|01|33|89)|47\d|7\d\d|700)|LNK' |
    ForEach-Object { ($_.Line -replace '\[[A-Z]:.*$', '').Trim() } | Sort-Object -Unique | Select-Object -First 60
exit $rc

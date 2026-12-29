$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
& windres -I . pet/app.rc -O coff -o work/pet/icon.o
if ($LASTEXITCODE) { throw '资源编译未通过' }
& g++ -std=c++17 -O3 -static -s -municode -mwindows -finput-charset=UTF-8 -Wall -Wno-cast-function-type '-Wl,--dynamicbase,--nxcompat,--high-entropy-va' pet/main.cpp work/pet/icon.o -o work/next/Nemo.exe -lz -lshell32 -lgdi32 -luser32 -lwinmm -lwtsapi32 -luuid -lpsapi -lgdiplus -lole32
if ($LASTEXITCODE) {throw '桌宠编译未通过'}
Get-Item work/next/Nemo.exe | Select-Object Name,Length

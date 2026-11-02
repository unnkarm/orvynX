@echo off
set "PATH=C:\Windows\System32;C:\Windows;C:\Windows\System32\wbem;C:\Windows\System32\WindowsPowerShell\v1.0;%PATH%"
set "LOKY_MAX_CPU_COUNT=2"
set "MPLCONFIGDIR=%~dp0backend\uploads\mpl"
C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe %*

@echo off
cd /d "%~dp0"
set /a n=0
for /f "usebackq eol=# delims=" %%u in ("urls.txt") do (
    set /a n+=1
    echo.
    echo ===== Bai !n!: %%u =====
    call "%~dp0dh.bat" save "%%u"
)
echo.
echo Xong het.
pause
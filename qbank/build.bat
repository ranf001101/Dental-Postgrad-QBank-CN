@echo off
cd /d "%~dp0"
echo === Dental-Postgrad-QBank-CN Builder ===
echo Running build_qbank.py ...

python -X utf8 build_qbank.py > build_log.txt 2>&1
if %errorlevel% equ 0 goto done

echo python failed or not found, trying py -3 ... >> build_log.txt
py -3 -X utf8 build_qbank.py >> build_log.txt 2>&1
if %errorlevel% equ 0 goto done

echo [ERROR] Python 3 not found or script failed. See build_log.txt above. >> build_log.txt

:done
type build_log.txt
echo.
echo === Finished. Log saved to build_log.txt ===
pause

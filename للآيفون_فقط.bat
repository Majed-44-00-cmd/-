@echo off
chcp 65001 > nul
title برنامج مساند أ - للآيفون

echo.
echo ===============================================
echo    📱 برنامج مساند أ - للآيفون
echo ===============================================
echo.

echo 🔍 جاري الحصول على عنوان IP...

:: الحصول على عنوان IP
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| findstr /i "IPv4"') do (
    for /f "tokens=1" %%j in ("%%i") do (
        set IP=%%j
        goto :found
    )
)

:found
if "%IP%"=="" (
    set IP=192.168.1.100
    echo ⚠️  لم يتم العثور على عنوان IP
) else (
    echo ✅ عنوان IP: %IP%
)

echo.
echo ===============================================
echo    📱 للآيفون - افتح Safari واكتب:
echo.
echo    http://%IP%:5000
echo.
echo    🔑 اسم المستخدم: admin
echo    🔒 كلمة المرور: admin123
echo ===============================================
echo.

echo 📝 ملاحظات للآيفون:
echo    1. تأكد أن الآيفون والكمبيوتر على نفس WiFi
echo    2. افتح Safari (ليس Chrome)
echo    3. إذا لم يعمل، جرب:
echo       - http://192.168.1.6:5000
echo       - http://192.168.0.6:5000
echo       - http://10.0.0.6:5000
echo    4. بعد فتح الموقع، اضغط Share ثم Add to Home Screen
echo.

echo 🚀 جاري تشغيل البرنامج...
echo ⚠️  لا تغلق هذه النافذة
echo.

python app.py

echo.
echo 📱 تم إيقاف البرنامج
pause

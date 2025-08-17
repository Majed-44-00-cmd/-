@echo off
chcp 65001 > nul
title برنامج إدارة سرية مساند أ - رابط الجوال

echo.
echo ===============================================
echo    📱 برنامج إدارة سرية مساند أ
echo    🌐 رابط الوصول من الجوال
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
    echo ⚠️  لم يتم العثور على عنوان IP، سيتم استخدام عنوان افتراضي
) else (
    echo ✅ تم العثور على عنوان IP: %IP%
)

echo.
echo ===============================================
echo    📱 رابط الوصول من الجوال
echo ===============================================
echo.
echo 🌐 افتح متصفح الجوال واكتب هذا الرابط:
echo.
echo    http://%IP%:5000
echo.
echo 📋 أو امسح QR Code إذا كان متاحاً
echo.
echo 🔑 بيانات الدخول:
echo    👤 اسم المستخدم: admin
echo    🔒 كلمة المرور: admin123
echo.
echo ===============================================
echo.

echo 📝 ملاحظات مهمة:
echo    1. تأكد أن الجوال والكمبيوتر على نفس WiFi
echo    2. إذا لم يعمل الرابط، جرب:
echo       - http://localhost:5000 (للكمبيوتر فقط)
echo       - http://127.0.0.1:5000 (للكمبيوتر فقط)
echo    3. لإيقاف البرنامج اضغط Ctrl+C
echo.

echo 🚀 جاري تشغيل البرنامج...
echo.

:: إنشاء ملف HTML مع الرابط
echo ^<html^>^<head^>^<title^>رابط الجوال^</title^>^</head^> > mobile_link.html
echo ^<body style="font-family: Arial; text-align: center; padding: 50px;"^> >> mobile_link.html
echo ^<h1^>رابط الوصول من الجوال^</h1^> >> mobile_link.html
echo ^<h2^>^<a href="http://%IP%:5000"^>http://%IP%:5000^</a^>^</h2^> >> mobile_link.html
echo ^<p^>اسم المستخدم: admin^</p^> >> mobile_link.html
echo ^<p^>كلمة المرور: admin123^</p^> >> mobile_link.html
echo ^</body^>^</html^> >> mobile_link.html

echo 📄 تم إنشاء ملف mobile_link.html مع الرابط
echo.

:: تشغيل البرنامج
python app.py

echo.
echo 📱 تم إيقاف البرنامج
pause

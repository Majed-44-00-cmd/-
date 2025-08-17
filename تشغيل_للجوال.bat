@echo off
chcp 65001 > nul
title برنامج إدارة سرية مساند أ - تشغيل للجوال

echo.
echo ===============================================
echo    🚀 برنامج إدارة سرية مساند أ
echo    📱 إعداد للوصول من الجوال
echo ===============================================
echo.

echo 🔍 جاري فحص المتطلبات...

:: فحص Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت!
    echo يرجى تثبيت Python من: https://python.org
    pause
    exit /b 1
)

echo ✅ Python مثبت

:: فحص المتطلبات
echo 🔧 جاري تثبيت المتطلبات...
pip install -r requirements.txt >nul 2>&1

echo.
echo 🌐 جاري الحصول على عنوان IP...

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
echo    📱 معلومات الوصول للبرنامج
echo ===============================================
echo.
echo 💻 من الكمبيوتر:
echo    http://localhost:5000
echo.
echo 📱 من الجوال أو أي جهاز آخر:
echo    http://%IP%:5000
echo.
echo 🔑 بيانات الدخول الافتراضية:
echo    👤 اسم المستخدم: admin
echo    🔒 كلمة المرور: admin123
echo.
echo ===============================================
echo.

echo 🚀 جاري تشغيل البرنامج...
echo.
echo ⚠️  تأكد من أن:
echo    1. الجوال والكمبيوتر على نفس الشبكة (WiFi)
echo    2. جدار الحماية يسمح بالاتصال على المنفذ 5000
echo    3. استخدم العنوان الصحيح في متصفح الجوال
echo.
echo 🔄 لإيقاف البرنامج اضغط Ctrl+C
echo.

:: تشغيل البرنامج
python app.py

echo.
echo 📱 تم إيقاف البرنامج
pause

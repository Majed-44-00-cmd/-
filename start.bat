@echo off
chcp 65001 >nul
title برنامج إدارة سرية مساند أ - مشغل النظام

echo ========================================
echo    برنامج إدارة سرية مساند أ v2.0
echo         مشغل النظام المتقدم
echo ========================================
echo.

echo [1/2] فتح واجهة التشغيل...
start "" "launcher.html"

echo [2/2] انتظار أوامر المستخدم...
echo.
echo ========================================
echo تم فتح واجهة التشغيل في المتصفح
echo.
echo استخدم الواجهة لتشغيل البرنامج
echo أو اضغط أي مفتاح لتشغيل مباشر
echo ========================================
echo.

pause

echo جاري التشغيل المباشر...
echo.

echo [1/4] التحقق من Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo خطأ: Python غير مثبت أو غير موجود في PATH
    echo يرجى تثبيت Python 3.8 أو أحدث
    pause
    exit /b 1
)

echo [2/4] تثبيت المتطلبات...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo تحذير: قد تكون بعض المتطلبات غير مثبتة بشكل صحيح
)

echo [3/4] إنشاء المجلدات المطلوبة...
if not exist "backups" mkdir backups

echo [4/4] تشغيل البرنامج...
echo.
echo ========================================
echo البرنامج يعمل الآن على:
echo http://localhost:5000
echo.
echo لإيقاف البرنامج اضغط Ctrl+C
echo ========================================
echo.

python app.py

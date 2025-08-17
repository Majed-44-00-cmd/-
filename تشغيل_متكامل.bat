@echo off
chcp 65001 >nul
title برنامج إدارة سرية مساند أ - التشغيل المتكامل

echo ========================================
echo    برنامج إدارة سرية مساند أ v2.0
echo         التشغيل المتكامل
echo ========================================
echo.

echo [1/5] فتح واجهة التشغيل...
start "" "launcher.html"
timeout /t 2 /nobreak >nul

echo [2/5] التحقق من Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ خطأ: Python غير مثبت أو غير موجود في PATH
    echo يرجى تثبيت Python 3.8 أو أحدث من: https://python.org
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Python متوفر
)

echo [3/5] تثبيت المتطلبات...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ⚠️ تحذير: قد تكون بعض المتطلبات غير مثبتة بشكل صحيح
    echo جاري المتابعة...
) else (
    echo ✅ تم تثبيت المتطلبات
)

echo [4/5] إنشاء المجلدات المطلوبة...
if not exist "backups" (
    mkdir backups
    echo ✅ تم إنشاء مجلد النسخ الاحتياطي
)

echo [5/5] تشغيل البرنامج...
echo.
echo ========================================
echo 🚀 البرنامج يعمل الآن على:
echo    http://localhost:5000
echo.
echo 🌐 تم فتح واجهة التشغيل في المتصفح
echo 💡 استخدم واجهة التشغيل للتحكم
echo.
echo ⚠️ لإيقاف البرنامج:
echo    - استخدم زر "إيقاف البرنامج" في الواجهة
echo    - أو اضغط Ctrl+C هنا
echo ========================================
echo.

python app.py

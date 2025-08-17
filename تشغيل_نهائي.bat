@echo off
chcp 65001 >nul
title برنامج إدارة سرية مساند أ - التشغيل النهائي

echo.
echo ████████████████████████████████████████████████████████
echo █                                                      █
echo █        برنامج إدارة سرية مساند أ v2.0                █
echo █              التشغيل النهائي المتكامل               █
echo █                                                      █
echo ████████████████████████████████████████████████████████
echo.

echo 🔍 فحص المتطلبات...
echo.

REM فحص Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت!
    echo.
    echo 📥 يرجى تثبيت Python من: https://python.org
    echo ⚠️ تأكد من إضافة Python إلى PATH أثناء التثبيت
    echo.
    pause
    exit /b 1
) else (
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do echo ✅ Python %%i متوفر
)

REM فحص الملفات المطلوبة
if not exist "app.py" (
    echo ❌ ملف app.py غير موجود!
    pause
    exit /b 1
) else (
    echo ✅ ملف البرنامج الرئيسي موجود
)

if not exist "launcher.html" (
    echo ❌ ملف launcher.html غير موجود!
    pause
    exit /b 1
) else (
    echo ✅ صفحة التشغيل موجودة
)

echo.
echo 📦 تثبيت المتطلبات...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ⚠️ تحذير: قد تكون بعض المتطلبات غير مثبتة
) else (
    echo ✅ تم تثبيت المتطلبات بنجاح
)

REM إنشاء المجلدات
if not exist "backups" mkdir backups >nul 2>&1

echo.
echo 🚀 بدء التشغيل...
echo.
echo ════════════════════════════════════════════════════════
echo  سيتم فتح صفحة التشغيل في المتصفح خلال ثوان...
echo  استخدم صفحة التشغيل للتحكم في البرنامج
echo ════════════════════════════════════════════════════════
echo.

REM تشغيل خادم صفحة التشغيل
python launcher_server.py

echo.
echo 📴 تم إيقاف النظام
pause

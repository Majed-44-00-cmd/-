@echo off
chcp 65001 >nul
echo ========================================
echo    برنامج إدارة سرية مساند أ v2.0
echo ========================================
echo.

echo [1/4] التحقق من Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo خطأ: Python غير مثبت أو غير موجود في PATH
    echo يرجى تثبيت Python 3.8 أو أحدث
    pause
    exit /b 1
)

echo [2/4] جاري تثبيت المتطلبات...
pip install -r requirements.txt
if errorlevel 1 (
    echo خطأ في تثبيت المتطلبات
    pause
    exit /b 1
)

echo [3/4] إنشاء مجلد النسخ الاحتياطي...
if not exist "backups" mkdir backups

echo [4/4] جاري تشغيل التطبيق...
echo.
echo ========================================
echo التطبيق جاهز للاستخدام!
echo.
echo الرابط: http://localhost:5000
echo.
echo الميزات الجديدة:
echo - إدارة الأفراد
echo - التقارير التفصيلية
echo - لوحة التحكم
echo - النسخ الاحتياطي
echo - نظام الإشعارات
echo.
echo لإيقاف التطبيق اضغط Ctrl+C
echo ========================================
echo.

python app.py

echo.
echo تم إيقاف التطبيق
pause

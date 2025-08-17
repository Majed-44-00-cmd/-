@echo off
chcp 65001 >nul

echo ========================================
echo    برنامج إدارة سرية مساند أ v2.0
echo ========================================
echo.
echo جاري فتح واجهة التشغيل...
echo.

start "" "launcher.html"

echo تم فتح واجهة التشغيل في المتصفح
echo يمكنك إغلاق هذه النافذة الآن
echo.
timeout /t 3 /nobreak >nul

exit

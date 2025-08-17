@echo off
chcp 65001 > nul
title رفع البرنامج على GitHub

echo.
echo ===============================================
echo    📤 رفع البرنامج على GitHub
echo ===============================================
echo.

echo 🔧 جاري تهيئة Git...
git init

echo 📁 جاري إضافة الملفات...
git add .

echo 💬 جاري إنشاء commit...
git commit -m "إضافة برنامج إدارة سرية مساند أ"

echo 🌐 يرجى إدخال رابط المستودع الخاص بك:
echo مثال: https://github.com/username/musaned-a-management.git
set /p REPO_URL="رابط المستودع: "

echo 🔗 جاري ربط المستودع...
git branch -M main
git remote add origin %REPO_URL%

echo 📤 جاري رفع الملفات...
git push -u origin main

echo.
echo ✅ تم رفع البرنامج بنجاح!
echo 🔗 يمكنك الآن الانتقال للخطوة التالية
echo.
pause

@echo off
chcp 65001 > nul
title برنامج مساند أ مع Ngrok

echo.
echo ===============================================
echo    🌐 برنامج مساند أ مع Ngrok
echo    📱 للوصول من الآيفون من أي مكان
echo ===============================================
echo.

echo 🔧 تأكد من وضع ملف ngrok.exe في نفس المجلد
echo.

echo 🚀 جاري تشغيل البرنامج...
start "Flask App" python app.py

echo ⏳ انتظر 5 ثوان لتشغيل البرنامج...
timeout /t 5 /nobreak > nul

echo 🌐 جاري تشغيل Ngrok...
echo.
echo 📱 ستحصل على رابط مثل: https://abc123.ngrok.io
echo 🔗 استخدم هذا الرابط على الآيفون
echo.

ngrok http 5000

echo.
echo 📱 تم إيقاف Ngrok
pause

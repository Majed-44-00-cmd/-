@echo off
chcp 65001 > nul
title تفعيل Hotspot للبرنامج

echo.
echo ===============================================
echo    📶 تفعيل Hotspot من الكمبيوتر
echo    📱 للوصول للبرنامج بدون WiFi
echo ===============================================
echo.

echo 🔧 جاري تفعيل Mobile Hotspot...

:: تفعيل Mobile Hotspot
netsh wlan set hostednetwork mode=allow ssid="Musaned-A-Program" key="admin123456"
netsh wlan start hostednetwork

echo.
echo ✅ تم تفعيل Hotspot بنجاح!
echo.
echo ===============================================
echo    📱 معلومات الاتصال
echo ===============================================
echo.
echo 📶 اسم الشبكة: Musaned-A-Program
echo 🔒 كلمة المرور: admin123456
echo.
echo 📋 خطوات الاستخدام:
echo    1. اتصل بالشبكة من الجوال
echo    2. افتح البرنامج: http://192.168.137.1:5000
echo    3. سجل دخول: admin / admin123
echo.
echo ⚠️  ملاحظة: تأكد من تفعيل Mobile Hotspot في إعدادات Windows
echo.

echo 🚀 جاري تشغيل البرنامج...
echo.

:: تشغيل البرنامج
python app.py

echo.
echo 📶 لإيقاف Hotspot اضغط أي زر...
pause

:: إيقاف Hotspot
netsh wlan stop hostednetwork
echo ✅ تم إيقاف Hotspot

pause

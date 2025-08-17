@echo off
chcp 65001 > nul
title تحضير البرنامج للنشر على Railway

echo.
echo ===============================================
echo    🚀 تحضير البرنامج للنشر على Railway
echo    🌐 بديل أفضل من Netlify
echo ===============================================
echo.

echo ⚠️  لماذا Railway وليس Netlify؟
echo    ❌ Netlify: يدعم HTML/CSS/JS فقط
echo    ✅ Railway: يدعم Python/Flask + قواعد البيانات
echo.

echo 🔍 جاري فحص الملفات المطلوبة...

:: فحص وجود الملفات
if exist "app.py" (
    echo ✅ app.py موجود
) else (
    echo ❌ app.py غير موجود!
    pause
    exit /b 1
)

if exist "requirements.txt" (
    echo ✅ requirements.txt موجود
) else (
    echo ❌ requirements.txt غير موجود!
    pause
    exit /b 1
)

if exist "Procfile" (
    echo ✅ Procfile موجود
) else (
    echo ❌ Procfile غير موجود!
    pause
    exit /b 1
)

if exist "templates\" (
    echo ✅ مجلد templates موجود
) else (
    echo ❌ مجلد templates غير موجود!
    pause
    exit /b 1
)

echo.
echo ✅ جميع الملفات المطلوبة موجودة!
echo.

echo ===============================================
echo    📋 الخطوات التالية
echo ===============================================
echo.
echo 1. 🔗 اذهب إلى: https://railway.app
echo    - أنشئ حساب مجاني
echo.
echo 2. 🔗 اذهب إلى: https://github.com
echo    - أنشئ مستودع جديد باسم: musaned-a-management
echo.
echo 3. 📤 ارفع هذه الملفات إلى GitHub:
echo    - app.py
echo    - requirements.txt
echo    - Procfile
echo    - runtime.txt
echo    - مجلد templates/
echo    - مجلد static/ (إن وجد)
echo.
echo 4. 🔗 في Railway:
echo    - اختر "Deploy from GitHub repo"
echo    - اختر المستودع الذي أنشأته
echo    - انتظر النشر (3-5 دقائق)
echo.
echo 5. 🌐 احصل على الرابط:
echo    - Settings → Domains → Generate Domain
echo    - مثال: https://musaned-a.railway.app
echo.

echo ===============================================
echo    🔑 بيانات الدخول (ستبقى نفسها)
echo ===============================================
echo.
echo 👤 اسم المستخدم: admin
echo 🔒 كلمة المرور: admin123
echo.

echo ===============================================
echo    📱 مميزات Railway
echo ===============================================
echo.
echo ✅ مجاني 100%%
echo ✅ يعمل من أي مكان في العالم
echo ✅ يعمل على الجوال والكمبيوتر
echo ✅ لا يحتاج تشغيل الكمبيوتر
echo ✅ SSL مجاني (https)
echo ✅ رابط دائم
echo.

echo 🔗 للمساعدة المفصلة، اقرأ ملف:
echo    دليل_Railway_كامل.md
echo.

echo 🚀 ابدأ الآن بإنشاء حساب على Railway!
echo.
pause

:: فتح المواقع المطلوبة
echo 🌐 جاري فتح المواقع المطلوبة...
start https://railway.app
timeout /t 2 /nobreak > nul
start https://github.com

echo.
echo ✅ تم فتح المواقع في المتصفح
echo 📖 اقرأ الدليل المفصل في: دليل_Railway_كامل.md
echo.
pause

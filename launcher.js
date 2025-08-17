// ملف JavaScript لتشغيل البرنامج من صفحة التشغيل

class ProgramLauncher {
    constructor() {
        this.serverProcess = null;
        this.checkInterval = null;
        this.isServerRunning = false;
    }

    // تشغيل البرنامج الفعلي
    async launchRealProgram() {
        try {
            // محاولة تشغيل البرنامج باستخدام fetch API
            const response = await fetch('/launch', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ action: 'start' })
            });

            if (response.ok) {
                return true;
            }
        } catch (error) {
            console.log('لا يمكن تشغيل البرنامج عبر API، جاري المحاولة بطريقة أخرى...');
        }

        // محاولة تشغيل البرنامج باستخدام Node.js (إذا كان متاحاً)
        if (typeof require !== 'undefined') {
            try {
                const { exec } = require('child_process');
                
                exec('python app.py', { cwd: '.' }, (error, stdout, stderr) => {
                    if (error) {
                        console.error('خطأ في تشغيل البرنامج:', error);
                        return false;
                    }
                    console.log('مخرجات البرنامج:', stdout);
                    if (stderr) {
                        console.error('أخطاء:', stderr);
                    }
                });
                
                return true;
            } catch (error) {
                console.log('Node.js غير متاح');
            }
        }

        // محاولة تشغيل البرنامج باستخدام Electron API (إذا كان متاحاً)
        if (window.electronAPI) {
            try {
                await window.electronAPI.launchProgram();
                return true;
            } catch (error) {
                console.log('Electron API غير متاح');
            }
        }

        // إذا فشلت جميع الطرق، نعرض تعليمات للمستخدم
        this.showManualInstructions();
        return false;
    }

    // عرض تعليمات التشغيل اليدوي
    showManualInstructions() {
        const consoleText = document.getElementById('consoleText');
        if (consoleText) {
            consoleText.innerHTML += `
                <div style="color: #f39c12;">
                    ═══════════════════════════════════════
                    تعليمات التشغيل اليدوي:
                    ═══════════════════════════════════════
                </div>
                <div style="color: #ecf0f1;">
                    1. افتح موجه الأوامر (Command Prompt)
                    2. انتقل إلى مجلد البرنامج
                    3. اكتب: python app.py
                    4. اضغط Enter
                </div>
                <div style="color: #f39c12;">
                    أو انقر نقراً مزدوجاً على ملف run.bat
                </div>
                <div style="color: #e74c3c;">
                    ═══════════════════════════════════════
                </div>
            `;
        }
    }

    // فحص حالة الخادم الفعلي
    async checkRealServerStatus() {
        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 3000);

            const response = await fetch('http://localhost:5000', {
                method: 'GET',
                signal: controller.signal
            });

            clearTimeout(timeoutId);

            if (response.ok) {
                this.isServerRunning = true;
                return true;
            }
        } catch (error) {
            this.isServerRunning = false;
            return false;
        }
        return false;
    }

    // إيقاف البرنامج
    async stopRealProgram() {
        try {
            // محاولة إيقاف البرنامج عبر API
            const response = await fetch('http://localhost:5000/shutdown', {
                method: 'POST'
            });

            if (response.ok) {
                return true;
            }
        } catch (error) {
            console.log('لا يمكن إيقاف البرنامج عبر API');
        }

        // محاولة إيقاف البرنامج باستخدام Electron API
        if (window.electronAPI) {
            try {
                await window.electronAPI.stopProgram();
                return true;
            } catch (error) {
                console.log('Electron API غير متاح للإيقاف');
            }
        }

        return false;
    }

    // تحديث واجهة المستخدم
    updateUI(isRunning) {
        const statusText = document.getElementById('serverStatus');
        const statusIndicator = document.getElementById('statusIndicator');
        const openBtn = document.getElementById('openBrowserBtn');
        const stopBtn = document.getElementById('stopBtn');
        const systemStatus = document.getElementById('systemStatus');

        if (isRunning) {
            if (statusText) statusText.textContent = 'متصل';
            if (statusIndicator) statusIndicator.className = 'status-indicator status-online';
            if (openBtn) openBtn.style.display = 'inline-block';
            if (stopBtn) stopBtn.style.display = 'inline-block';
            if (systemStatus) systemStatus.textContent = 'يعمل بنجاح';
        } else {
            if (statusText) statusText.textContent = 'غير متصل';
            if (statusIndicator) statusIndicator.className = 'status-indicator status-offline';
            if (openBtn) openBtn.style.display = 'none';
            if (stopBtn) stopBtn.style.display = 'none';
            if (systemStatus) systemStatus.textContent = 'جاهز للتشغيل';
        }
    }

    // بدء المراقبة الدورية
    startMonitoring() {
        if (this.checkInterval) {
            clearInterval(this.checkInterval);
        }

        this.checkInterval = setInterval(async () => {
            const isRunning = await this.checkRealServerStatus();
            this.updateUI(isRunning);
        }, 3000);
    }

    // إيقاف المراقبة
    stopMonitoring() {
        if (this.checkInterval) {
            clearInterval(this.checkInterval);
            this.checkInterval = null;
        }
    }
}

// إنشاء مثيل من المشغل
const launcher = new ProgramLauncher();

// تصدير الدوال للاستخدام في HTML
window.launchProgram = async function() {
    const loadingSpinner = document.getElementById('loadingSpinner');
    const progressContainer = document.getElementById('progressContainer');
    const consoleOutput = document.getElementById('consoleOutput');

    // إظهار مؤشرات التحميل
    if (loadingSpinner) loadingSpinner.style.display = 'block';
    if (progressContainer) progressContainer.style.display = 'block';
    if (consoleOutput) consoleOutput.style.display = 'block';

    // محاولة تشغيل البرنامج الفعلي
    const success = await launcher.launchRealProgram();

    if (success) {
        // بدء المراقبة
        launcher.startMonitoring();
        
        // فحص فوري بعد 3 ثوان
        setTimeout(async () => {
            const isRunning = await launcher.checkRealServerStatus();
            launcher.updateUI(isRunning);
        }, 3000);
    }

    // إخفاء مؤشرات التحميل بعد 5 ثوان
    setTimeout(() => {
        if (loadingSpinner) loadingSpinner.style.display = 'none';
        if (progressContainer) progressContainer.style.display = 'none';
    }, 5000);
};

window.stopProgram = async function() {
    const success = await launcher.stopRealProgram();
    
    if (success) {
        launcher.stopMonitoring();
        launcher.updateUI(false);
        
        const consoleText = document.getElementById('consoleText');
        if (consoleText) {
            consoleText.innerHTML += `<div style="color: #e74c3c;">تم إيقاف الخادم بنجاح</div>`;
        }
    } else {
        const consoleText = document.getElementById('consoleText');
        if (consoleText) {
            consoleText.innerHTML += `<div style="color: #f39c12;">يرجى إيقاف البرنامج يدوياً بالضغط على Ctrl+C في نافذة الأوامر</div>`;
        }
    }
};

window.openBrowser = function() {
    window.open('http://localhost:5000', '_blank');
};

// بدء المراقبة عند تحميل الصفحة
document.addEventListener('DOMContentLoaded', function() {
    launcher.startMonitoring();
    
    // فحص أولي
    setTimeout(async () => {
        const isRunning = await launcher.checkRealServerStatus();
        launcher.updateUI(isRunning);
    }, 1000);
});

// تنظيف عند إغلاق الصفحة
window.addEventListener('beforeunload', function() {
    launcher.stopMonitoring();
});

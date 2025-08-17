#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
خادم مساعد لصفحة التشغيل
يوفر API للتحكم في تشغيل وإيقاف البرنامج الرئيسي
"""

import subprocess
import sys
import os
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import webbrowser

class LauncherHandler(BaseHTTPRequestHandler):
    """معالج طلبات صفحة التشغيل"""
    
    def do_GET(self):
        """معالجة طلبات GET"""
        if self.path == '/status':
            self.send_status_response()
        elif self.path == '/':
            self.send_launcher_page()
        else:
            self.send_error(404)
    
    def do_POST(self):
        """معالجة طلبات POST"""
        if self.path == '/api/launch':
            self.handle_launch_request()
        elif self.path == '/api/stop':
            self.handle_stop_request()
        else:
            self.send_error(404)
    
    def send_status_response(self):
        """إرسال حالة البرنامج"""
        try:
            # فحص إذا كان البرنامج الرئيسي يعمل
            import requests
            response = requests.get('http://localhost:5000', timeout=2)
            status = {'running': True, 'message': 'البرنامج يعمل'}
        except:
            status = {'running': False, 'message': 'البرنامج متوقف'}
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(status, ensure_ascii=False).encode('utf-8'))
    
    def handle_launch_request(self):
        """معالجة طلب تشغيل البرنامج"""
        try:
            # تشغيل البرنامج الرئيسي في عملية منفصلة
            if sys.platform.startswith('win'):
                subprocess.Popen(['python', 'app.py'], 
                               creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen(['python3', 'app.py'])
            
            response = {'success': True, 'message': 'تم بدء تشغيل البرنامج'}
        except Exception as e:
            response = {'success': False, 'message': f'خطأ في التشغيل: {str(e)}'}
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
    
    def handle_stop_request(self):
        """معالجة طلب إيقاف البرنامج"""
        try:
            # محاولة إيقاف البرنامج بلطف
            import requests
            requests.post('http://localhost:5000/shutdown', timeout=2)
            response = {'success': True, 'message': 'تم إيقاف البرنامج'}
        except:
            response = {'success': False, 'message': 'لم يتم العثور على البرنامج'}
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
    
    def send_launcher_page(self):
        """إرسال صفحة التشغيل"""
        try:
            with open('launcher.html', 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
        except FileNotFoundError:
            self.send_error(404, 'صفحة التشغيل غير موجودة')
    
    def log_message(self, format, *args):
        """تعطيل رسائل السجل"""
        pass

def start_launcher_server():
    """بدء خادم صفحة التشغيل"""
    server_address = ('localhost', 8080)
    httpd = HTTPServer(server_address, LauncherHandler)
    
    print("🚀 خادم صفحة التشغيل يعمل على: http://localhost:8080")
    print("🌐 فتح صفحة التشغيل في المتصفح...")
    
    # فتح صفحة التشغيل في المتصفح
    threading.Timer(1.0, lambda: webbrowser.open('http://localhost:8080')).start()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف خادم صفحة التشغيل")
        httpd.shutdown()

if __name__ == '__main__':
    # التأكد من وجود الملفات المطلوبة
    if not os.path.exists('launcher.html'):
        print("❌ خطأ: ملف launcher.html غير موجود")
        sys.exit(1)
    
    if not os.path.exists('app.py'):
        print("❌ خطأ: ملف app.py غير موجود")
        sys.exit(1)
    
    # بدء الخادم
    start_launcher_server()

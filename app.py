from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, Response
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, timedelta
import os
import secrets
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import re
import shutil
import json

app = Flask(__name__)
# توليد مفتاح سري آمن
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///musanad_company.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# نموذج المستخدمين
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), default='user')  # admin, user
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# decorator للتحقق من تسجيل الدخول
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('يجب تسجيل الدخول أولاً', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# decorator للتحقق من صلاحيات الإدارة
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('يجب تسجيل الدخول أولاً', 'error')
            return redirect(url_for('login'))

        user = User.query.get(session['user_id'])
        if not user or user.role != 'admin':
            flash('ليس لديك صلاحية للوصول لهذه الصفحة', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# قائمة أفراد السرية (16 فرد)
COMPANY_MEMBERS = [
    'أحمد محمد علي',
    'محمد أحمد حسن',
    'علي محمد أحمد',
    'حسن علي محمد',
    'عبدالله أحمد علي',
    'محمود حسن أحمد',
    'يوسف علي حسن',
    'إبراهيم محمد حسن',
    'عمر أحمد محمود',
    'خالد محمد علي',
    'سعد حسن محمد',
    'فهد علي أحمد',
    'عبدالرحمن محمد حسن',
    'طارق أحمد علي',
    'نايف حسن محمود',
    'سلطان محمد أحمد'
]

# نماذج قاعدة البيانات
class CompanyMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    rank = db.Column(db.String(50), nullable=True)  # الرتبة
    military_number = db.Column(db.String(20), nullable=True, unique=True)  # الرقم العسكري
    phone = db.Column(db.String(20), nullable=True)  # رقم الهاتف
    join_date = db.Column(db.Date, nullable=True)  # تاريخ الالتحاق
    status = db.Column(db.String(20), default='نشط')  # الحالة: نشط، منقول، متقاعد
    notes = db.Column(db.Text, nullable=True)  # ملاحظات
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<CompanyMember {self.name}>'

class AbsenceRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    member_name = db.Column(db.String(100), nullable=False)
    absence_reason = db.Column(db.String(50), nullable=False)  # إجازة، مرضي، مهمة، بدون عذر
    commander_signature = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class FieldObservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    member_or_group = db.Column(db.String(200), nullable=False)
    observation = db.Column(db.Text, nullable=False)
    observation_type = db.Column(db.String(20), nullable=False)  # إيجابية، سلبية
    action_taken = db.Column(db.String(50), nullable=False)  # تنبيه، إشادة، توجيه
    commander_signature = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class LeaveRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    member_name = db.Column(db.String(100), nullable=False)
    leave_type = db.Column(db.String(50), nullable=False)  # رخصة قائد، رخصة من قائد الكتيبة
    duration = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# دالة للتحقق من صحة البيانات
def validate_date(date_string):
    """التحقق من صحة التاريخ"""
    try:
        datetime.strptime(date_string, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_member_name(name):
    """التحقق من أن اسم الفرد موجود في قاعدة البيانات"""
    return CompanyMember.query.filter_by(name=name, status='نشط').first() is not None

def sanitize_input(text):
    """تنظيف النص المدخل"""
    if not text:
        return ""
    return text.strip()[:500]  # حد أقصى 500 حرف

def init_default_members():
    """تهيئة الأفراد الافتراضيين إذا لم يكونوا موجودين"""
    if CompanyMember.query.count() == 0:
        for member_name in COMPANY_MEMBERS:
            member = CompanyMember(name=member_name, status='نشط')
            db.session.add(member)
        db.session.commit()
        print("تم إضافة الأفراد الافتراضيين")

def get_active_members():
    """جلب قائمة الأفراد النشطين"""
    return CompanyMember.query.filter_by(status='نشط').order_by(CompanyMember.name).all()

# تسجيل الدخول
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('يرجى إدخال اسم المستخدم وكلمة المرور', 'error')
            return render_template('auth/login.html')

        user = User.query.filter_by(username=username, is_active=True).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['full_name'] = user.full_name
            session['role'] = user.role

            # تحديث آخر تسجيل دخول
            user.last_login = datetime.utcnow()
            db.session.commit()

            flash(f'مرحباً بك {user.full_name}', 'success')
            return redirect(url_for('index'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')

    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('تم تسجيل الخروج بنجاح', 'info')
    return redirect(url_for('login'))

# الصفحة الرئيسية
@app.route('/')
@login_required
def index():
    """الصفحة الرئيسية"""
    # إحصائيات شاملة
    total_members = CompanyMember.query.count()
    total_absences = AbsenceRecord.query.count()
    total_observations = FieldObservation.query.count()
    total_leaves = LeaveRecord.query.count()

    # إحصائيات إضافية
    active_members = CompanyMember.query.filter_by(status='نشط').count()
    recent_absences_count = AbsenceRecord.query.filter(
        AbsenceRecord.created_at >= datetime.now() - timedelta(days=7)
    ).count()

    # آخر السجلات
    recent_absences = AbsenceRecord.query.order_by(AbsenceRecord.created_at.desc()).limit(5).all()
    recent_observations = FieldObservation.query.order_by(FieldObservation.created_at.desc()).limit(5).all()
    recent_leaves = LeaveRecord.query.order_by(LeaveRecord.created_at.desc()).limit(5).all()

    return render_template('index.html',
                         total_members=total_members,
                         total_absences=total_absences,
                         total_observations=total_observations,
                         total_leaves=total_leaves,
                         active_members=active_members,
                         recent_absences_count=recent_absences_count,
                         recent_absences=recent_absences,
                         recent_observations=recent_observations,
                         recent_leaves=recent_leaves)

# سجل الغياب
@app.route('/absence')
@login_required
def absence_list():
    records = AbsenceRecord.query.order_by(AbsenceRecord.date.desc()).all()
    return render_template('absence/list.html', records=records)

@app.route('/absence/add', methods=['GET', 'POST'])
@login_required
def add_absence():
    if request.method == 'POST':
        # التحقق من صحة البيانات
        date_str = request.form.get('date', '').strip()
        member_name = request.form.get('member_name', '').strip()
        absence_reason = request.form.get('absence_reason', '').strip()
        commander_signature = sanitize_input(request.form.get('commander_signature', ''))

        active_members = get_active_members()

        # التحقق من الحقول المطلوبة
        if not all([date_str, member_name, absence_reason, commander_signature]):
            flash('جميع الحقول مطلوبة', 'error')
            return render_template('absence/add.html', members=active_members)

        # التحقق من صحة التاريخ
        if not validate_date(date_str):
            flash('تاريخ غير صحيح', 'error')
            return render_template('absence/add.html', members=active_members)

        # التحقق من اسم الفرد
        if not validate_member_name(member_name):
            flash('اسم الفرد غير موجود في القائمة', 'error')
            return render_template('absence/add.html', members=active_members)

        # التحقق من سبب الغياب
        valid_reasons = ['إجازة', 'مرضي', 'مهمة', 'بدون عذر']
        if absence_reason not in valid_reasons:
            flash('سبب الغياب غير صحيح', 'error')
            return render_template('absence/add.html', members=active_members)

        try:
            record = AbsenceRecord(
                date=datetime.strptime(date_str, '%Y-%m-%d').date(),
                member_name=member_name,
                absence_reason=absence_reason,
                commander_signature=commander_signature
            )
            db.session.add(record)
            db.session.commit()

            # إنشاء إشعار
            notification_type = 'warning' if absence_reason == 'بدون عذر' else 'info'
            create_notification(
                f'غياب جديد: {member_name}',
                f'تم تسجيل غياب للفرد {member_name} بسبب: {absence_reason}',
                notification_type
            )

            flash('تم إضافة سجل الغياب بنجاح', 'success')
            return redirect(url_for('absence_list'))
        except Exception as e:
            db.session.rollback()
            flash('حدث خطأ أثناء حفظ البيانات', 'error')

    active_members = get_active_members()
    return render_template('absence/add.html', members=active_members)

@app.route('/absence/edit/<int:record_id>', methods=['GET', 'POST'])
def edit_absence(record_id):
    """تعديل سجل غياب"""
    record = AbsenceRecord.query.get_or_404(record_id)

    if request.method == 'POST':
        date_str = request.form.get('date')
        member_name = sanitize_input(request.form.get('member_name'))
        absence_reason = request.form.get('absence_reason')
        commander_signature = sanitize_input(request.form.get('commander_signature'))

        # التحقق من صحة البيانات
        if not all([date_str, member_name, absence_reason, commander_signature]):
            flash('جميع الحقول مطلوبة', 'error')
        else:
            try:
                record.date = datetime.strptime(date_str, '%Y-%m-%d').date()
                record.member_name = member_name
                record.absence_reason = absence_reason
                record.commander_signature = commander_signature

                db.session.commit()

                # إنشاء إشعار
                create_notification(
                    f'تم تعديل سجل غياب: {member_name}',
                    f'تم تعديل سجل غياب للفرد {member_name} بتاريخ {date_str}',
                    'info'
                )

                flash('تم تعديل سجل الغياب بنجاح', 'success')
                return redirect(url_for('absence_list'))
            except Exception as e:
                db.session.rollback()
                flash('حدث خطأ أثناء تعديل البيانات', 'error')

    active_members = get_active_members()
    return render_template('absence/edit.html', record=record, members=active_members)

@app.route('/absence/delete/<int:record_id>', methods=['POST'])
def delete_absence(record_id):
    """حذف سجل غياب"""
    record = AbsenceRecord.query.get_or_404(record_id)

    try:
        member_name = record.member_name
        date_str = record.date.strftime('%Y-%m-%d')

        db.session.delete(record)
        db.session.commit()

        # إنشاء إشعار
        create_notification(
            f'تم حذف سجل غياب: {member_name}',
            f'تم حذف سجل غياب للفرد {member_name} بتاريخ {date_str}',
            'warning'
        )

        flash('تم حذف سجل الغياب بنجاح', 'success')
    except Exception as e:
        db.session.rollback()
        flash('حدث خطأ أثناء حذف السجل', 'error')

    return redirect(url_for('absence_list'))

@app.route('/absence/view/<int:record_id>')
def view_absence(record_id):
    """عرض تفاصيل سجل غياب"""
    record = AbsenceRecord.query.get_or_404(record_id)
    return jsonify({
        'id': record.id,
        'date': record.date.strftime('%Y-%m-%d'),
        'member_name': record.member_name,
        'absence_reason': record.absence_reason,
        'commander_signature': record.commander_signature,
        'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S')
    })

# الملاحظات الميدانية
@app.route('/observations')
@login_required
def observations_list():
    records = FieldObservation.query.order_by(FieldObservation.date.desc()).all()
    return render_template('observations/list.html', records=records)

@app.route('/observations/add', methods=['GET', 'POST'])
@login_required
def add_observation():
    if request.method == 'POST':
        # جلب البيانات من النموذج
        date_str = request.form.get('date')
        member_or_group = sanitize_input(request.form.get('member_or_group'))
        observation = sanitize_input(request.form.get('observation'))
        observation_type = request.form.get('observation_type')
        action_taken = sanitize_input(request.form.get('action_taken'))
        commander_signature = sanitize_input(request.form.get('commander_signature'))

        # التحقق من صحة البيانات
        if not all([date_str, member_or_group, observation, observation_type, action_taken, commander_signature]):
            flash('جميع الحقول مطلوبة', 'error')
        else:
            try:
                record = FieldObservation(
                    date=datetime.strptime(date_str, '%Y-%m-%d').date(),
                    member_or_group=member_or_group,
                    observation=observation,
                    observation_type=observation_type,
                    action_taken=action_taken,
                    commander_signature=commander_signature
                )
                db.session.add(record)
                db.session.commit()

                # إنشاء إشعار
                notification_type = 'warning'  # جميع الملاحظات تحتاج انتباه
                create_notification(
                    f'ملاحظة ميدانية جديدة: {member_or_group}',
                    f'تم تسجيل ملاحظة {observation_type} للفرد/المجموعة {member_or_group}',
                    notification_type
                )

                flash('تم إضافة الملاحظة الميدانية بنجاح', 'success')
                return redirect(url_for('observations_list'))
            except Exception as e:
                db.session.rollback()
                flash('حدث خطأ أثناء إضافة الملاحظة', 'error')

    active_members = get_active_members()
    return render_template('observations/add.html', members=active_members)

@app.route('/observations/edit/<int:record_id>', methods=['GET', 'POST'])
def edit_observation(record_id):
    """تعديل ملاحظة ميدانية"""
    record = FieldObservation.query.get_or_404(record_id)

    if request.method == 'POST':
        date_str = request.form.get('date')
        member_or_group = sanitize_input(request.form.get('member_or_group'))
        observation = sanitize_input(request.form.get('observation'))
        observation_type = request.form.get('observation_type')
        action_taken = sanitize_input(request.form.get('action_taken'))
        commander_signature = sanitize_input(request.form.get('commander_signature'))

        # التحقق من صحة البيانات
        if not all([date_str, member_or_group, observation, observation_type, action_taken, commander_signature]):
            flash('جميع الحقول مطلوبة', 'error')
        else:
            try:
                record.date = datetime.strptime(date_str, '%Y-%m-%d').date()
                record.member_or_group = member_or_group
                record.observation = observation
                record.observation_type = observation_type
                record.action_taken = action_taken
                record.commander_signature = commander_signature

                db.session.commit()

                # إنشاء إشعار
                notification_type = 'success' if observation_type == 'إيجابية' else 'warning'
                create_notification(
                    f'تم تعديل ملاحظة: {member_or_group}',
                    f'تم تعديل ملاحظة {observation_type} للفرد/المجموعة {member_or_group}',
                    notification_type
                )

                flash('تم تعديل الملاحظة الميدانية بنجاح', 'success')
                return redirect(url_for('observations_list'))
            except Exception as e:
                db.session.rollback()
                flash('حدث خطأ أثناء تعديل البيانات', 'error')

    active_members = get_active_members()
    return render_template('observations/edit.html', record=record, members=active_members)

@app.route('/observations/delete/<int:record_id>', methods=['POST'])
def delete_observation(record_id):
    """حذف ملاحظة ميدانية"""
    record = FieldObservation.query.get_or_404(record_id)

    try:
        member_or_group = record.member_or_group
        observation_type = record.observation_type
        date_str = record.date.strftime('%Y-%m-%d')

        db.session.delete(record)
        db.session.commit()

        # إنشاء إشعار
        create_notification(
            f'تم حذف ملاحظة: {member_or_group}',
            f'تم حذف ملاحظة {observation_type} للفرد/المجموعة {member_or_group} بتاريخ {date_str}',
            'warning'
        )

        flash('تم حذف الملاحظة الميدانية بنجاح', 'success')
    except Exception as e:
        db.session.rollback()
        flash('حدث خطأ أثناء حذف الملاحظة', 'error')

    return redirect(url_for('observations_list'))

@app.route('/observations/view/<int:record_id>')
def view_observation(record_id):
    """عرض تفاصيل ملاحظة ميدانية"""
    record = FieldObservation.query.get_or_404(record_id)
    return jsonify({
        'id': record.id,
        'date': record.date.strftime('%Y-%m-%d'),
        'member_or_group': record.member_or_group,
        'observation': record.observation,
        'observation_type': record.observation_type,
        'action_taken': record.action_taken,
        'commander_signature': record.commander_signature,
        'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S')
    })

# سجل الرخص - نسخة مبسطة ومضمونة العمل
@app.route('/leaves')
@login_required
def leaves_list():
    """عرض قائمة الرخص"""
    records = LeaveRecord.query.order_by(LeaveRecord.date.desc()).all()
    return render_template('leaves/list_new.html', records=records)

@app.route('/leaves/add', methods=['GET', 'POST'])
@login_required
def add_leave():
    """إضافة رخصة جديدة - نسخة مبسطة"""
    if request.method == 'POST':
        # جلب البيانات
        date_str = request.form['date']
        member_name = request.form['member_name']
        leave_type = request.form['leave_type']
        duration = request.form['duration']

        # تحويل التاريخ
        leave_date = datetime.strptime(date_str, '%Y-%m-%d').date()

        # إنشاء السجل
        record = LeaveRecord(
            date=leave_date,
            member_name=member_name,
            leave_type=leave_type,
            duration=duration
        )

        # حفظ
        db.session.add(record)
        db.session.commit()

        flash('تم إضافة الرخصة بنجاح', 'success')
        return redirect(url_for('leaves_list'))

    # عرض النموذج
    active_members = CompanyMember.query.filter_by(status='نشط').all()
    return render_template('leaves/add_new.html', members=active_members)

@app.route('/leaves/edit/<int:record_id>', methods=['GET', 'POST'])
def edit_leave(record_id):
    """تعديل سجل رخصة"""
    record = LeaveRecord.query.get_or_404(record_id)

    if request.method == 'POST':
        date_str = request.form.get('date')
        member_name = sanitize_input(request.form.get('member_name'))
        leave_type = request.form.get('leave_type')
        duration = sanitize_input(request.form.get('duration'))

        # التحقق من صحة البيانات
        if not all([date_str, member_name, leave_type, duration]):
            flash('جميع الحقول مطلوبة', 'error')
        else:
            try:
                record.date = datetime.strptime(date_str, '%Y-%m-%d').date()
                record.member_name = member_name
                record.leave_type = leave_type
                record.duration = duration

                db.session.commit()

                # إنشاء إشعار
                create_notification(
                    f'تم تعديل رخصة: {member_name}',
                    f'تم تعديل {leave_type} للفرد {member_name} لمدة {duration}',
                    'info'
                )

                flash('تم تعديل سجل الرخصة بنجاح', 'success')
                return redirect(url_for('leaves_list'))
            except Exception as e:
                db.session.rollback()
                flash('حدث خطأ أثناء تعديل البيانات', 'error')

    active_members = get_active_members()
    return render_template('leaves/edit.html', record=record, members=active_members)

@app.route('/leaves/delete/<int:record_id>', methods=['POST'])
def delete_leave(record_id):
    """حذف سجل رخصة"""
    record = LeaveRecord.query.get_or_404(record_id)

    try:
        member_name = record.member_name
        leave_type = record.leave_type
        date_str = record.date.strftime('%Y-%m-%d')

        db.session.delete(record)
        db.session.commit()

        # إنشاء إشعار
        create_notification(
            f'تم حذف رخصة: {member_name}',
            f'تم حذف {leave_type} للفرد {member_name} بتاريخ {date_str}',
            'warning'
        )

        flash('تم حذف سجل الرخصة بنجاح', 'success')
    except Exception as e:
        db.session.rollback()
        flash('حدث خطأ أثناء حذف السجل', 'error')

    return redirect(url_for('leaves_list'))

@app.route('/leaves/view/<int:record_id>')
@login_required
def view_leave(record_id):
    """عرض تفاصيل سجل رخصة"""
    try:
        record = LeaveRecord.query.get_or_404(record_id)
        return jsonify({
            'id': record.id,
            'date': record.date.strftime('%Y-%m-%d'),
            'member_name': record.member_name,
            'leave_type': record.leave_type,
            'duration': record.duration,
            'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({'error': 'حدث خطأ في تحميل البيانات'}), 500

# إدارة الأفراد
@app.route('/members')
@login_required
def members_list():
    members = CompanyMember.query.order_by(CompanyMember.name).all()
    return render_template('members/list.html', members=members)

@app.route('/members/add', methods=['GET', 'POST'])
@login_required
def add_member():
    if request.method == 'POST':
        # التحقق من صحة البيانات
        name = sanitize_input(request.form.get('name', ''))
        rank = sanitize_input(request.form.get('rank', ''))
        military_number = sanitize_input(request.form.get('military_number', ''))
        phone = sanitize_input(request.form.get('phone', ''))
        join_date_str = request.form.get('join_date', '').strip()
        notes = sanitize_input(request.form.get('notes', ''))

        # التحقق من الحقول المطلوبة
        if not name:
            flash('اسم الفرد مطلوب', 'error')
            return render_template('members/add.html')

        # التحقق من عدم تكرار الاسم
        existing_member = CompanyMember.query.filter_by(name=name).first()
        if existing_member:
            flash('هذا الاسم موجود بالفعل', 'error')
            return render_template('members/add.html')

        # التحقق من عدم تكرار الرقم العسكري
        if military_number:
            existing_number = CompanyMember.query.filter_by(military_number=military_number).first()
            if existing_number:
                flash('هذا الرقم العسكري موجود بالفعل', 'error')
                return render_template('members/add.html')

        # التحقق من صحة التاريخ
        join_date = None
        if join_date_str:
            if not validate_date(join_date_str):
                flash('تاريخ الالتحاق غير صحيح', 'error')
                return render_template('members/add.html')
            join_date = datetime.strptime(join_date_str, '%Y-%m-%d').date()

        try:
            member = CompanyMember(
                name=name,
                rank=rank if rank else None,
                military_number=military_number if military_number else None,
                phone=phone if phone else None,
                join_date=join_date,
                notes=notes if notes else None,
                status='نشط'
            )
            db.session.add(member)
            db.session.commit()
            flash('تم إضافة الفرد بنجاح', 'success')
            return redirect(url_for('members_list'))
        except Exception as e:
            db.session.rollback()
            flash('حدث خطأ أثناء حفظ البيانات', 'error')

    return render_template('members/add.html')

@app.route('/members/edit/<int:member_id>', methods=['GET', 'POST'])
def edit_member(member_id):
    member = CompanyMember.query.get_or_404(member_id)

    if request.method == 'POST':
        # التحقق من صحة البيانات
        name = sanitize_input(request.form.get('name', ''))
        rank = sanitize_input(request.form.get('rank', ''))
        military_number = sanitize_input(request.form.get('military_number', ''))
        phone = sanitize_input(request.form.get('phone', ''))
        join_date_str = request.form.get('join_date', '').strip()
        status = request.form.get('status', 'نشط')
        notes = sanitize_input(request.form.get('notes', ''))

        # التحقق من الحقول المطلوبة
        if not name:
            flash('اسم الفرد مطلوب', 'error')
            return render_template('members/edit.html', member=member)

        # التحقق من عدم تكرار الاسم (باستثناء الفرد الحالي)
        existing_member = CompanyMember.query.filter(
            CompanyMember.name == name,
            CompanyMember.id != member_id
        ).first()
        if existing_member:
            flash('هذا الاسم موجود بالفعل', 'error')
            return render_template('members/edit.html', member=member)

        # التحقق من عدم تكرار الرقم العسكري (باستثناء الفرد الحالي)
        if military_number:
            existing_number = CompanyMember.query.filter(
                CompanyMember.military_number == military_number,
                CompanyMember.id != member_id
            ).first()
            if existing_number:
                flash('هذا الرقم العسكري موجود بالفعل', 'error')
                return render_template('members/edit.html', member=member)

        # التحقق من صحة التاريخ
        join_date = None
        if join_date_str:
            if not validate_date(join_date_str):
                flash('تاريخ الالتحاق غير صحيح', 'error')
                return render_template('members/edit.html', member=member)
            join_date = datetime.strptime(join_date_str, '%Y-%m-%d').date()

        try:
            member.name = name
            member.rank = rank if rank else None
            member.military_number = military_number if military_number else None
            member.phone = phone if phone else None
            member.join_date = join_date
            member.status = status
            member.notes = notes if notes else None
            member.updated_at = datetime.utcnow()

            db.session.commit()
            flash('تم تحديث بيانات الفرد بنجاح', 'success')
            return redirect(url_for('members_list'))
        except Exception as e:
            db.session.rollback()
            flash('حدث خطأ أثناء حفظ البيانات', 'error')

    return render_template('members/edit.html', member=member)

@app.route('/members/delete/<int:member_id>', methods=['POST'])
def delete_member(member_id):
    member = CompanyMember.query.get_or_404(member_id)

    # التحقق من وجود سجلات مرتبطة بالفرد
    absence_count = AbsenceRecord.query.filter_by(member_name=member.name).count()
    observation_count = FieldObservation.query.filter_by(member_or_group=member.name).count()
    leave_count = LeaveRecord.query.filter_by(member_name=member.name).count()

    if absence_count > 0 or observation_count > 0 or leave_count > 0:
        flash('لا يمكن حذف هذا الفرد لوجود سجلات مرتبطة به. يمكنك تغيير حالته إلى "منقول" أو "متقاعد"', 'error')
        return redirect(url_for('members_list'))

    try:
        db.session.delete(member)
        db.session.commit()
        flash('تم حذف الفرد بنجاح', 'success')
    except Exception as e:
        db.session.rollback()
        flash('حدث خطأ أثناء حذف الفرد', 'error')

    return redirect(url_for('members_list'))

# API endpoints
@app.route('/api/member/<int:member_id>/stats')
def member_stats(member_id):
    """جلب إحصائيات الفرد"""
    member = CompanyMember.query.get_or_404(member_id)

    # إحصائيات الغياب
    absence_stats = {
        'total': AbsenceRecord.query.filter_by(member_name=member.name).count(),
        'leave': AbsenceRecord.query.filter_by(member_name=member.name, absence_reason='إجازة').count(),
        'sick': AbsenceRecord.query.filter_by(member_name=member.name, absence_reason='مرضي').count(),
        'mission': AbsenceRecord.query.filter_by(member_name=member.name, absence_reason='مهمة').count(),
        'unauthorized': AbsenceRecord.query.filter_by(member_name=member.name, absence_reason='بدون عذر').count()
    }

    # إحصائيات الملاحظات
    observation_stats = {
        'total': FieldObservation.query.filter_by(member_or_group=member.name).count(),
        'positive': FieldObservation.query.filter_by(member_or_group=member.name, observation_type='إيجابية').count(),
        'negative': FieldObservation.query.filter_by(member_or_group=member.name, observation_type='سلبية').count()
    }

    # إحصائيات الرخص
    leave_stats = {
        'total': LeaveRecord.query.filter_by(member_name=member.name).count(),
        'commander': LeaveRecord.query.filter_by(member_name=member.name, leave_type='رخصة قائد').count(),
        'battalion': LeaveRecord.query.filter_by(member_name=member.name, leave_type='رخصة من قائد الكتيبة').count()
    }

    return jsonify({
        'member': {
            'id': member.id,
            'name': member.name,
            'rank': member.rank,
            'status': member.status
        },
        'absence': absence_stats,
        'observations': observation_stats,
        'leaves': leave_stats
    })

@app.route('/api/member/<member_name>/validate')
def validate_member_api(member_name):
    """التحقق من صحة اسم الفرد"""
    is_valid = validate_member_name(member_name)
    return jsonify({'valid': is_valid})

# التقارير
@app.route('/reports')
@login_required
def reports_index():
    """صفحة التقارير الرئيسية"""
    return render_template('reports/index.html')

@app.route('/reports/company')
def company_report():
    """تقرير شامل للسرية"""
    # إحصائيات عامة
    total_members = CompanyMember.query.count()
    active_members = CompanyMember.query.filter_by(status='نشط').count()
    transferred_members = CompanyMember.query.filter_by(status='منقول').count()
    retired_members = CompanyMember.query.filter_by(status='متقاعد').count()

    # إحصائيات السجلات
    total_absences = AbsenceRecord.query.count()
    total_observations = FieldObservation.query.count()
    total_leaves = LeaveRecord.query.count()

    # إحصائيات الغياب حسب السبب
    absence_by_reason = {
        'إجازة': AbsenceRecord.query.filter_by(absence_reason='إجازة').count(),
        'مرضي': AbsenceRecord.query.filter_by(absence_reason='مرضي').count(),
        'مهمة': AbsenceRecord.query.filter_by(absence_reason='مهمة').count(),
        'بدون عذر': AbsenceRecord.query.filter_by(absence_reason='بدون عذر').count()
    }

    # إحصائيات الملاحظات
    positive_observations = FieldObservation.query.filter_by(observation_type='إيجابية').count()
    negative_observations = FieldObservation.query.filter_by(observation_type='سلبية').count()

    # إحصائيات الرخص
    commander_leaves = LeaveRecord.query.filter_by(leave_type='رخصة قائد').count()
    battalion_leaves = LeaveRecord.query.filter_by(leave_type='رخصة من قائد الكتيبة').count()

    # أحدث السجلات
    recent_absences = AbsenceRecord.query.order_by(AbsenceRecord.created_at.desc()).limit(5).all()
    recent_observations = FieldObservation.query.order_by(FieldObservation.created_at.desc()).limit(5).all()
    recent_leaves = LeaveRecord.query.order_by(LeaveRecord.created_at.desc()).limit(5).all()

    return render_template('reports/company.html',
                         total_members=total_members,
                         active_members=active_members,
                         transferred_members=transferred_members,
                         retired_members=retired_members,
                         total_absences=total_absences,
                         total_observations=total_observations,
                         total_leaves=total_leaves,
                         absence_by_reason=absence_by_reason,
                         positive_observations=positive_observations,
                         negative_observations=negative_observations,
                         commander_leaves=commander_leaves,
                         battalion_leaves=battalion_leaves,
                         recent_absences=recent_absences,
                         recent_observations=recent_observations,
                         recent_leaves=recent_leaves)

@app.route('/dashboard')
@login_required
def dashboard():
    """لوحة التحكم المتقدمة"""
    from datetime import timedelta

    # إحصائيات عامة
    total_members = CompanyMember.query.count()
    active_members = CompanyMember.query.filter_by(status='نشط').count()

    # إحصائيات هذا الشهر
    current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    next_month = current_month_start.replace(month=current_month_start.month + 1) if current_month_start.month < 12 else current_month_start.replace(year=current_month_start.year + 1, month=1)

    monthly_absences = AbsenceRecord.query.filter(
        AbsenceRecord.created_at >= current_month_start,
        AbsenceRecord.created_at < next_month
    ).count()

    monthly_observations = FieldObservation.query.filter(
        FieldObservation.created_at >= current_month_start,
        FieldObservation.created_at < next_month
    ).count()

    monthly_leaves = LeaveRecord.query.filter(
        LeaveRecord.created_at >= current_month_start,
        LeaveRecord.created_at < next_month
    ).count()

    # إحصائيات الأسبوع الماضي
    week_ago = datetime.now() - timedelta(days=7)
    weekly_absences = AbsenceRecord.query.filter(AbsenceRecord.created_at >= week_ago).count()
    weekly_observations = FieldObservation.query.filter(FieldObservation.created_at >= week_ago).count()
    weekly_leaves = LeaveRecord.query.filter(LeaveRecord.created_at >= week_ago).count()

    # أكثر الأفراد غياباً
    from sqlalchemy import func
    top_absent_members = db.session.query(
        AbsenceRecord.member_name,
        func.count(AbsenceRecord.id).label('absence_count')
    ).group_by(AbsenceRecord.member_name).order_by(func.count(AbsenceRecord.id).desc()).limit(5).all()

    # أكثر الأفراد حصولاً على ملاحظات إيجابية
    top_positive_members = db.session.query(
        FieldObservation.member_or_group,
        func.count(FieldObservation.id).label('positive_count')
    ).filter_by(observation_type='إيجابية').group_by(FieldObservation.member_or_group).order_by(func.count(FieldObservation.id).desc()).limit(5).all()

    # إحصائيات الرتب
    rank_stats = db.session.query(
        CompanyMember.rank,
        func.count(CompanyMember.id).label('count')
    ).filter(CompanyMember.rank.isnot(None)).group_by(CompanyMember.rank).all()

    # بيانات الرسوم البيانية - آخر 6 أشهر
    monthly_data = []
    for i in range(6):
        month_start = (datetime.now().replace(day=1) - timedelta(days=30*i)).replace(hour=0, minute=0, second=0, microsecond=0)
        month_end = month_start.replace(month=month_start.month + 1) if month_start.month < 12 else month_start.replace(year=month_start.year + 1, month=1)

        month_absences = AbsenceRecord.query.filter(
            AbsenceRecord.created_at >= month_start,
            AbsenceRecord.created_at < month_end
        ).count()

        month_observations = FieldObservation.query.filter(
            FieldObservation.created_at >= month_start,
            FieldObservation.created_at < month_end
        ).count()

        month_leaves = LeaveRecord.query.filter(
            LeaveRecord.created_at >= month_start,
            LeaveRecord.created_at < month_end
        ).count()

        monthly_data.append({
            'month': month_start.strftime('%Y-%m'),
            'absences': month_absences,
            'observations': month_observations,
            'leaves': month_leaves
        })

    monthly_data.reverse()  # ترتيب من الأقدم للأحدث

    return render_template('dashboard/index.html',
                         total_members=total_members,
                         active_members=active_members,
                         monthly_absences=monthly_absences,
                         monthly_observations=monthly_observations,
                         monthly_leaves=monthly_leaves,
                         weekly_absences=weekly_absences,
                         weekly_observations=weekly_observations,
                         weekly_leaves=weekly_leaves,
                         top_absent_members=top_absent_members,
                         top_positive_members=top_positive_members,
                         rank_stats=rank_stats,
                         monthly_data=monthly_data)

# نظام النسخ الاحتياطي
@app.route('/backup')
def backup_index():
    """صفحة إدارة النسخ الاحتياطي"""
    import os
    backup_dir = 'backups'
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)

    # قائمة النسخ الاحتياطية الموجودة
    backups = []
    if os.path.exists(backup_dir):
        for file in os.listdir(backup_dir):
            if file.endswith('.db'):
                file_path = os.path.join(backup_dir, file)
                file_size = os.path.getsize(file_path)
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                backups.append({
                    'name': file,
                    'size': file_size,
                    'created': file_time
                })

    backups.sort(key=lambda x: x['created'], reverse=True)

    return render_template('backup/index.html', backups=backups)

@app.route('/backup/create')
def create_backup():
    """إنشاء نسخة احتياطية"""
    import shutil
    import os

    try:
        backup_dir = 'backups'
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)

        # اسم الملف مع التاريخ والوقت
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f'backup_{timestamp}.db'
        backup_path = os.path.join(backup_dir, backup_filename)

        # نسخ قاعدة البيانات
        shutil.copy2('musanad_company.db', backup_path)

        flash(f'تم إنشاء النسخة الاحتياطية بنجاح: {backup_filename}', 'success')
    except Exception as e:
        flash(f'حدث خطأ أثناء إنشاء النسخة الاحتياطية: {str(e)}', 'error')

    return redirect(url_for('backup_index'))

@app.route('/backup/restore/<filename>')
def restore_backup(filename):
    """استعادة نسخة احتياطية"""
    import shutil
    import os

    try:
        backup_path = os.path.join('backups', filename)

        if not os.path.exists(backup_path):
            flash('الملف المطلوب غير موجود', 'error')
            return redirect(url_for('backup_index'))

        # إنشاء نسخة احتياطية من الحالة الحالية قبل الاستعادة
        current_backup = f'before_restore_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        shutil.copy2('musanad_company.db', os.path.join('backups', current_backup))

        # استعادة النسخة الاحتياطية
        shutil.copy2(backup_path, 'musanad_company.db')

        flash(f'تم استعادة النسخة الاحتياطية بنجاح: {filename}', 'success')
        flash(f'تم حفظ النسخة الحالية كـ: {current_backup}', 'info')
    except Exception as e:
        flash(f'حدث خطأ أثناء استعادة النسخة الاحتياطية: {str(e)}', 'error')

    return redirect(url_for('backup_index'))

@app.route('/backup/download/<filename>')
def download_backup(filename):
    """تحميل نسخة احتياطية"""
    from flask import send_file
    import os

    backup_path = os.path.join('backups', filename)

    if not os.path.exists(backup_path):
        flash('الملف المطلوب غير موجود', 'error')
        return redirect(url_for('backup_index'))

    return send_file(backup_path, as_attachment=True)

@app.route('/backup/delete/<filename>')
def delete_backup(filename):
    """حذف نسخة احتياطية"""
    import os

    try:
        backup_path = os.path.join('backups', filename)

        if os.path.exists(backup_path):
            os.remove(backup_path)
            flash(f'تم حذف النسخة الاحتياطية: {filename}', 'success')
        else:
            flash('الملف المطلوب غير موجود', 'error')
    except Exception as e:
        flash(f'حدث خطأ أثناء حذف النسخة الاحتياطية: {str(e)}', 'error')

    return redirect(url_for('backup_index'))

# نظام الإشعارات
class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(20), default='info')  # info, warning, danger, success
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=True)

def create_notification(title, message, notification_type='info', expires_in_days=7):
    """إنشاء إشعار جديد"""
    expires_at = datetime.utcnow() + timedelta(days=expires_in_days) if expires_in_days else None

    notification = Notification(
        title=title,
        message=message,
        type=notification_type,
        expires_at=expires_at
    )
    db.session.add(notification)
    db.session.commit()
    return notification

@app.route('/notifications')
def notifications_list():
    """عرض جميع الإشعارات"""
    notifications = Notification.query.filter(
        db.or_(
            Notification.expires_at.is_(None),
            Notification.expires_at > datetime.utcnow()
        )
    ).order_by(Notification.created_at.desc()).all()

    return render_template('notifications/list.html', notifications=notifications)

@app.route('/notifications/mark_read/<int:notification_id>')
def mark_notification_read(notification_id):
    """تمييز إشعار كمقروء"""
    notification = Notification.query.get_or_404(notification_id)
    notification.is_read = True
    db.session.commit()

    return redirect(url_for('notifications_list'))

@app.route('/notifications/mark_all_read')
def mark_all_notifications_read():
    """تمييز جميع الإشعارات كمقروءة"""
    Notification.query.filter_by(is_read=False).update({'is_read': True})
    db.session.commit()

    flash('تم تمييز جميع الإشعارات كمقروءة', 'success')
    return redirect(url_for('notifications_list'))

@app.route('/api/notifications/unread_count')
def unread_notifications_count():
    """عدد الإشعارات غير المقروءة"""
    count = Notification.query.filter_by(is_read=False).filter(
        db.or_(
            Notification.expires_at.is_(None),
            Notification.expires_at > datetime.utcnow()
        )
    ).count()

    return jsonify({'count': count})

# إضافة context processor للإشعارات ومعلومات المستخدم
@app.context_processor
def inject_notifications():
    """إضافة الإشعارات ومعلومات المستخدم لجميع القوالب"""
    # معلومات المستخدم
    current_user = None
    if 'user_id' in session:
        try:
            current_user = User.query.get(session['user_id'])
        except:
            current_user = None

    # الإشعارات
    unread_count = 0
    recent_notifications = []

    if current_user:
        try:
            unread_count = Notification.query.filter_by(is_read=False).filter(
                db.or_(
                    Notification.expires_at.is_(None),
                    Notification.expires_at > datetime.utcnow()
                )
            ).count()

            recent_notifications = Notification.query.filter_by(is_read=False).filter(
                db.or_(
                    Notification.expires_at.is_(None),
                    Notification.expires_at > datetime.utcnow()
                )
            ).order_by(Notification.created_at.desc()).limit(5).all()
        except:
            unread_count = 0
            recent_notifications = []

    return dict(
        unread_notifications_count=unread_count,
        recent_notifications=recent_notifications,
        current_user=current_user,
        user_session=session
    )

@app.route('/shutdown', methods=['POST'])
def shutdown():
    """إيقاف الخادم بأمان"""
    try:
        func = request.environ.get('werkzeug.server.shutdown')
        if func is None:
            raise RuntimeError('Not running with the Werkzeug Server')
        func()
        return jsonify({'success': True, 'message': 'تم إيقاف الخادم بنجاح'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'خطأ في الإيقاف: {str(e)}'})

# نظام التصدير
@app.route('/export')
def export_index():
    """صفحة التصدير الرئيسية"""
    return render_template('export/index.html')

@app.route('/export/excel/<data_type>')
def export_to_excel(data_type):
    """تصدير البيانات إلى Excel"""
    try:
        import pandas as pd
        from io import BytesIO

        output = BytesIO()

        if data_type == 'members':
            # تصدير بيانات الأفراد
            members = CompanyMember.query.all()
            data = []
            for member in members:
                data.append({
                    'الاسم': member.name,
                    'الرتبة': member.rank or '',
                    'الرقم العسكري': member.military_number or '',
                    'رقم الهاتف': member.phone or '',
                    'تاريخ الالتحاق': member.join_date.strftime('%Y-%m-%d') if member.join_date else '',
                    'الحالة': member.status,
                    'الملاحظات': member.notes or '',
                    'تاريخ الإضافة': member.created_at.strftime('%Y-%m-%d %H:%M')
                })
            filename = 'افراد_السرية.xlsx'

        elif data_type == 'absences':
            # تصدير سجلات الغياب
            absences = AbsenceRecord.query.order_by(AbsenceRecord.date.desc()).all()
            data = []
            for absence in absences:
                data.append({
                    'التاريخ': absence.date.strftime('%Y-%m-%d'),
                    'اسم الفرد': absence.member_name,
                    'سبب الغياب': absence.absence_reason,
                    'توقيع القائد': absence.commander_signature,
                    'تاريخ التسجيل': absence.created_at.strftime('%Y-%m-%d %H:%M')
                })
            filename = 'سجل_الغياب.xlsx'

        elif data_type == 'observations':
            # تصدير الملاحظات الميدانية
            observations = FieldObservation.query.order_by(FieldObservation.date.desc()).all()
            data = []
            for obs in observations:
                data.append({
                    'التاريخ': obs.date.strftime('%Y-%m-%d'),
                    'الفرد/المجموعة': obs.member_or_group,
                    'الملاحظة': obs.observation,
                    'النوع': obs.observation_type,
                    'الإجراء المتخذ': obs.action_taken,
                    'توقيع القائد': obs.commander_signature,
                    'تاريخ التسجيل': obs.created_at.strftime('%Y-%m-%d %H:%M')
                })
            filename = 'الملاحظات_الميدانية.xlsx'

        elif data_type == 'leaves':
            # تصدير سجلات الرخص
            leaves = LeaveRecord.query.order_by(LeaveRecord.date.desc()).all()
            data = []
            for leave in leaves:
                data.append({
                    'التاريخ': leave.date.strftime('%Y-%m-%d'),
                    'اسم الفرد': leave.member_name,
                    'نوع الرخصة': leave.leave_type,
                    'المدة': leave.duration,
                    'تاريخ التسجيل': leave.created_at.strftime('%Y-%m-%d %H:%M')
                })
            filename = 'سجل_الرخص.xlsx'

        else:
            flash('نوع البيانات غير صحيح', 'error')
            return redirect(url_for('export_index'))

        # إنشاء DataFrame وحفظه كـ Excel
        df = pd.DataFrame(data)
        df.to_excel(output, index=False, engine='openpyxl')
        output.seek(0)

        from flask import Response
        return Response(
            output.getvalue(),
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={'Content-Disposition': f'attachment; filename={filename}'}
        )

    except ImportError:
        flash('مكتبة pandas غير مثبتة. يرجى تثبيتها لاستخدام ميزة التصدير', 'error')
        return redirect(url_for('export_index'))
    except Exception as e:
        flash(f'حدث خطأ أثناء التصدير: {str(e)}', 'error')
        return redirect(url_for('export_index'))

@app.route('/export/csv/<data_type>')
def export_to_csv(data_type):
    """تصدير البيانات إلى CSV"""
    try:
        import csv
        from io import StringIO

        output = StringIO()

        if data_type == 'members':
            members = CompanyMember.query.all()
            fieldnames = ['الاسم', 'الرتبة', 'الرقم العسكري', 'رقم الهاتف', 'تاريخ الالتحاق', 'الحالة', 'الملاحظات']
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()

            for member in members:
                writer.writerow({
                    'الاسم': member.name,
                    'الرتبة': member.rank or '',
                    'الرقم العسكري': member.military_number or '',
                    'رقم الهاتف': member.phone or '',
                    'تاريخ الالتحاق': member.join_date.strftime('%Y-%m-%d') if member.join_date else '',
                    'الحالة': member.status,
                    'الملاحظات': member.notes or ''
                })
            filename = 'افراد_السرية.csv'

        elif data_type == 'absences':
            absences = AbsenceRecord.query.order_by(AbsenceRecord.date.desc()).all()
            fieldnames = ['التاريخ', 'اسم الفرد', 'سبب الغياب', 'توقيع القائد']
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()

            for absence in absences:
                writer.writerow({
                    'التاريخ': absence.date.strftime('%Y-%m-%d'),
                    'اسم الفرد': absence.member_name,
                    'سبب الغياب': absence.absence_reason,
                    'توقيع القائد': absence.commander_signature
                })
            filename = 'سجل_الغياب.csv'

        else:
            flash('نوع البيانات غير صحيح', 'error')
            return redirect(url_for('export_index'))

        from flask import Response
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename={filename}'}
        )

    except Exception as e:
        flash(f'حدث خطأ أثناء التصدير: {str(e)}', 'error')
        return redirect(url_for('export_index'))

@app.route('/reports/member/<int:member_id>')
def member_report(member_id):
    """تقرير تفصيلي لفرد معين"""
    member = CompanyMember.query.get_or_404(member_id)

    # سجلات الغياب
    absences = AbsenceRecord.query.filter_by(member_name=member.name).order_by(AbsenceRecord.date.desc()).all()
    absence_stats = {
        'total': len(absences),
        'leave': len([a for a in absences if a.absence_reason == 'إجازة']),
        'sick': len([a for a in absences if a.absence_reason == 'مرضي']),
        'mission': len([a for a in absences if a.absence_reason == 'مهمة']),
        'unauthorized': len([a for a in absences if a.absence_reason == 'بدون عذر'])
    }

    # الملاحظات الميدانية
    observations = FieldObservation.query.filter_by(member_or_group=member.name).order_by(FieldObservation.date.desc()).all()
    observation_stats = {
        'total': len(observations),
        'positive': len([o for o in observations if o.observation_type == 'إيجابية']),
        'negative': len([o for o in observations if o.observation_type == 'سلبية'])
    }

    # سجلات الرخص
    leaves = LeaveRecord.query.filter_by(member_name=member.name).order_by(LeaveRecord.date.desc()).all()
    leave_stats = {
        'total': len(leaves),
        'commander': len([l for l in leaves if l.leave_type == 'رخصة قائد']),
        'battalion': len([l for l in leaves if l.leave_type == 'رخصة قائد الكتيبة'])
    }

    return render_template('reports/member.html',
                         member=member,
                         absences=absences,
                         absence_stats=absence_stats,
                         observations=observations,
                         observation_stats=observation_stats,
                         leaves=leaves,
                         leave_stats=leave_stats,
                         current_date=datetime.now().strftime('%Y-%m-%d %H:%M'))

def init_default_user():
    """إنشاء مستخدم افتراضي إذا لم يوجد أي مستخدم"""
    if User.query.count() == 0:
        admin_user = User(
            username='admin',
            full_name='مدير النظام',
            role='admin'
        )
        admin_user.set_password('admin123')

        db.session.add(admin_user)
        db.session.commit()
        print("تم إنشاء المستخدم الافتراضي:")
        print("اسم المستخدم: admin")
        print("كلمة المرور: admin123")
        print("يرجى تغيير كلمة المرور بعد أول تسجيل دخول")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_default_members()  # تهيئة الأفراد الافتراضيين
        init_default_user()     # تهيئة المستخدم الافتراضي

        # إنشاء إشعار ترحيبي إذا لم توجد إشعارات
        if Notification.query.count() == 0:
            welcome_notification = create_notification(
                'مرحباً بك في برنامج إدارة سرية مساند أ',
                'تم تشغيل النظام بنجاح. جميع الوحدات تعمل بكفاءة.',
                'success'
            )
            print("تم إنشاء إشعار ترحيبي")

    # تشغيل البرنامج مع إمكانية الوصول من الجوال
    print("=" * 60)
    print("🚀 برنامج إدارة سرية مساند أ")
    print("=" * 60)
    print("📱 يمكن الوصول للبرنامج من:")
    print("💻 الكمبيوتر: http://localhost:5000")
    print("📱 الجوال: http://192.168.1.6:5000")
    print("🌐 أي جهاز في الشبكة: http://[عنوان_IP]:5000")
    print("=" * 60)
    print("🔑 بيانات الدخول الافتراضية:")
    print("👤 اسم المستخدم: admin")
    print("🔒 كلمة المرور: admin123")
    print("=" * 60)

    # إعدادات للنشر على Railway
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_ENV', 'development') == 'development'

    app.run(debug=debug_mode, host='0.0.0.0', port=port, threaded=True)

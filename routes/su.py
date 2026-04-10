from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import University, SiteContent, SiteTheme, User
from utils import su_required
from werkzeug.security import generate_password_hash

# ✅ FIX: Use __name__ (double underscores) for proper blueprint registration
su_bp = Blueprint('su', __name__, url_prefix='/su')

@su_bp.route('/dashboard')
@login_required
@su_required
def dashboard():
    """SU Dashboard - Loads site settings for editing"""
    # Load existing content/theme so the form is pre-filled
    site_content = {c.key: c.value for c in SiteContent.query.all()}
    site_theme = {t.variable_name: t.value for t in SiteTheme.query.all()}
    return render_template('su_dashboard.html', site_content=site_content, site_theme=site_theme)

# ✅ FIX: Added the missing route causing the BuildError
@su_bp.route('/manage_universities', methods=['GET', 'POST'])
@login_required
@su_required
def manage_universities():
    """Manage Universities - Add/Delete"""
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            name = request.form.get('name')
            if not University.query.filter_by(name=name).first():
                new_uni = University(
                    name=name, 
                    uni_type=request.form.get('type'), 
                    website=request.form.get('website')
                )
                db.session.add(new_uni)
                db.session.commit()
                flash('University added successfully.', 'success')
            else:
                flash('University already exists.', 'warning')
                
        elif action == 'delete':
            uni_id = request.form.get('uni_id')
            uni = University.query.get(uni_id)
            if uni:
                db.session.delete(uni)
                db.session.commit()
                flash('University deleted.', 'warning')
                
        return redirect(url_for('su.manage_universities'))

    universities = University.query.order_by(University.name).all()
    return render_template('su_universities.html', universities=universities)

@su_bp.route('/save_content', methods=['POST'])
@login_required
@su_required
def save_content():
    """AJAX: Update Site Content (Title, Welcome Text)"""
    data = request.get_json()
    for key, value in data.items():
        if key == 'csrf_token': continue
        item = SiteContent.query.filter_by(key=key).first()
        if item:
            item.value = value
        else:
            db.session.add(SiteContent(key=key, value=value))
    db.session.commit()
    return jsonify({'status': 'success'})

@su_bp.route('/save_theme', methods=['POST'])
@login_required
@su_required
def save_theme():
    """AJAX: Update Site Theme (Colors, Font)"""
    data = request.get_json()
    for key, value in data.items():
        if key == 'csrf_token': continue
        item = SiteTheme.query.filter_by(variable_name=key).first()
        if item:
            item.value = value
        else:
            db.session.add(SiteTheme(variable_name=key, value=value))
    db.session.commit()
    return jsonify({'status': 'success'})

@su_bp.route('/create_user', methods=['POST'])
@login_required
@su_required
def create_user():
    """Create new Admin/SuperUser account"""
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')
    
    if User.query.filter_by(username=username).first():
        flash('Username already exists.', 'danger')
    else:
        hashed_pw = generate_password_hash(password, method='scrypt')
        new_user = User(username=username, password=hashed_pw, role=role)
        db.session.add(new_user)
        db.session.commit()
        flash(f'User {username} created as {role}.', 'success')
    return redirect(url_for('su.dashboard'))
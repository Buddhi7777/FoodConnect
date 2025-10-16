import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO, emit, join_room
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
from models import db, User, Donation, Request, Assignment, Notification, Message
from config import Config
from sqlalchemy import or_, and_, func

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*")

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def create_notification(user_id, title, message, notif_type):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=notif_type
    )
    db.session.add(notification)
    db.session.commit()
    socketio.emit('new_notification', {
        'id': notification.id,
        'title': notification.title,
        'message': notification.message,
        'type': notification.type,
        'created_at': notification.created_at.strftime('%Y-%m-%d %H:%M:%S')
    }, room=str(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        phone = request.form.get('phone')
        location = request.form.get('location')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))
        
        user = User(
            username=username,
            email=email,
            role=role,
            phone=phone,
            location=location
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=True)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'donor':
        donations = Donation.query.filter_by(donor_id=current_user.id).order_by(Donation.created_at.desc()).all()
        pending_requests = Request.query.filter_by(donor_id=current_user.id, status='pending').count()
        return render_template('donor_dashboard.html', donations=donations, pending_requests=pending_requests)
    
    elif current_user.role == 'receiver':
        donations = Donation.query.filter_by(status='available').order_by(Donation.created_at.desc()).all()
        my_requests = Request.query.filter_by(receiver_id=current_user.id).order_by(Request.created_at.desc()).all()
        return render_template('receiver_dashboard.html', donations=donations, my_requests=my_requests)
    
    elif current_user.role == 'volunteer':
        assignments = Assignment.query.filter_by(volunteer_id=current_user.id).order_by(Assignment.created_at.desc()).all()
        available_tasks = Assignment.query.filter_by(status='assigned').all()
        return render_template('volunteer_dashboard.html', assignments=assignments, available_tasks=available_tasks)
    
    elif current_user.role == 'admin':
        total_users = User.query.count()
        total_donations = Donation.query.count()
        active_donations = Donation.query.filter_by(status='available').count()
        total_requests = Request.query.count()
        return render_template('admin_dashboard.html', 
            total_users=total_users,
            total_donations=total_donations,
            active_donations=active_donations,
            total_requests=total_requests)
    
    return render_template('dashboard.html')

@app.route('/donation/new', methods=['GET', 'POST'])
@login_required
def new_donation():
    if current_user.role != 'donor':
        flash('Only donors can create donations', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        food_name = request.form.get('food_name')
        food_type = request.form.get('food_type')
        quantity = request.form.get('quantity')
        expiry_date = datetime.strptime(request.form.get('expiry_date'), '%Y-%m-%d').date()
        location = request.form.get('location')
        description = request.form.get('description')
        
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_path = f"uploads/{filename}"
        
        donation = Donation(
            donor_id=current_user.id,
            food_name=food_name,
            food_type=food_type,
            quantity=quantity,
            expiry_date=expiry_date,
            location=location,
            description=description,
            image_path=image_path
        )
        db.session.add(donation)
        db.session.commit()
        
        receivers = User.query.filter_by(role='receiver').all()
        for receiver in receivers:
            create_notification(
                receiver.id,
                'New Food Donation Available',
                f'{food_name} is now available in {location}',
                'new_donation'
            )
        
        flash('Donation posted successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('new_donation.html')

@app.route('/donation/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_donation(id):
    donation = Donation.query.get_or_404(id)
    
    if donation.donor_id != current_user.id:
        flash('You can only edit your own donations', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        donation.food_name = request.form.get('food_name')
        donation.food_type = request.form.get('food_type')
        donation.quantity = request.form.get('quantity')
        donation.expiry_date = datetime.strptime(request.form.get('expiry_date'), '%Y-%m-%d').date()
        donation.location = request.form.get('location')
        donation.description = request.form.get('description')
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                donation.image_path = f"uploads/{filename}"
        
        db.session.commit()
        flash('Donation updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('edit_donation.html', donation=donation)

@app.route('/donation/<int:id>/delete', methods=['POST'])
@login_required
def delete_donation(id):
    donation = Donation.query.get_or_404(id)
    
    if donation.donor_id != current_user.id and current_user.role != 'admin':
        flash('You can only delete your own donations', 'error')
        return redirect(url_for('dashboard'))
    
    db.session.delete(donation)
    db.session.commit()
    flash('Donation deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    food_type = request.args.get('type', '')
    location_filter = request.args.get('location', '')
    
    donations_query = Donation.query.filter_by(status='available')
    
    if query:
        donations_query = donations_query.filter(
            or_(
                Donation.food_name.ilike(f'%{query}%'),
                Donation.description.ilike(f'%{query}%')
            )
        )
    
    if food_type:
        donations_query = donations_query.filter_by(food_type=food_type)
    
    if location_filter:
        donations_query = donations_query.filter(Donation.location.ilike(f'%{location_filter}%'))
    
    donations = donations_query.order_by(Donation.created_at.desc()).all()
    food_types = db.session.query(Donation.food_type).distinct().all()
    
    return render_template('search.html', 
        donations=donations, 
        food_types=[ft[0] for ft in food_types],
        query=query,
        food_type=food_type,
        location_filter=location_filter)

@app.route('/request/create/<int:donation_id>', methods=['POST'])
@login_required
def create_request(donation_id):
    if current_user.role != 'receiver':
        return jsonify({'success': False, 'message': 'Only receivers can request donations'}), 403
    
    donation = Donation.query.get_or_404(donation_id)
    quantity = request.form.get('quantity_requested')
    message = request.form.get('message', '')
    
    new_request = Request(
        donation_id=donation_id,
        receiver_id=current_user.id,
        donor_id=donation.donor_id,
        quantity_requested=quantity,
        message=message
    )
    db.session.add(new_request)
    db.session.commit()
    
    create_notification(
        donation.donor_id,
        'New Request Received',
        f'{current_user.username} has requested {donation.food_name}',
        'new_request'
    )
    
    flash('Request sent successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/request/<int:id>/approve', methods=['POST'])
@login_required
def approve_request(id):
    req = Request.query.get_or_404(id)
    
    if req.donor_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    req.status = 'approved'
    req.donation.status = 'reserved'
    db.session.commit()
    
    create_notification(
        req.receiver_id,
        'Request Approved',
        f'Your request for {req.donation.food_name} has been approved',
        'request_approved'
    )
    
    volunteers = User.query.filter_by(role='volunteer').all()
    for volunteer in volunteers:
        create_notification(
            volunteer.id,
            'New Delivery Task Available',
            f'A delivery is needed from {req.donation.location}',
            'new_task'
        )
    
    flash('Request approved successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/request/<int:id>/reject', methods=['POST'])
@login_required
def reject_request(id):
    req = Request.query.get_or_404(id)
    
    if req.donor_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    req.status = 'rejected'
    db.session.commit()
    
    create_notification(
        req.receiver_id,
        'Request Rejected',
        f'Your request for {req.donation.food_name} has been rejected',
        'request_rejected'
    )
    
    flash('Request rejected.', 'info')
    return redirect(url_for('dashboard'))

@app.route('/assignment/create/<int:request_id>', methods=['POST'])
@login_required
def create_assignment(request_id):
    if current_user.role != 'donor':
        return jsonify({'success': False, 'message': 'Only donors can assign volunteers'}), 403
    
    req = Request.query.get_or_404(request_id)
    volunteer_id = request.form.get('volunteer_id')
    
    assignment = Assignment(
        request_id=request_id,
        volunteer_id=volunteer_id,
        pickup_location=req.donation.location,
        delivery_location=req.receiver.location or 'To be confirmed'
    )
    db.session.add(assignment)
    db.session.commit()
    
    create_notification(
        int(volunteer_id),
        'Delivery Task Assigned',
        f'You have been assigned to deliver {req.donation.food_name}',
        'assignment_created'
    )
    
    flash('Volunteer assigned successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/assignment/<int:id>/accept', methods=['POST'])
@login_required
def accept_assignment(id):
    assignment = Assignment.query.get_or_404(id)
    
    if assignment.volunteer_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    assignment.status = 'in_progress'
    db.session.commit()
    
    create_notification(
        assignment.request.donor_id,
        'Volunteer Accepted Task',
        f'{current_user.username} has accepted the delivery task',
        'assignment_accepted'
    )
    
    flash('Assignment accepted!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/assignment/<int:id>/complete', methods=['POST'])
@login_required
def complete_assignment(id):
    assignment = Assignment.query.get_or_404(id)
    
    if assignment.volunteer_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    assignment.status = 'completed'
    assignment.delivery_time = datetime.utcnow()
    assignment.request.status = 'completed'
    assignment.request.donation.status = 'donated'
    db.session.commit()
    
    create_notification(
        assignment.request.donor_id,
        'Delivery Completed',
        f'Your donation of {assignment.request.donation.food_name} has been delivered',
        'delivery_completed'
    )
    
    create_notification(
        assignment.request.receiver_id,
        'Donation Received',
        f'You have received {assignment.request.donation.food_name}',
        'donation_received'
    )
    
    flash('Assignment marked as completed!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/messages')
@login_required
def messages():
    conversations = db.session.query(
        User,
        func.max(Message.created_at).label('last_message')
    ).join(
        Message,
        or_(
            and_(Message.sender_id == current_user.id, Message.recipient_id == User.id),
            and_(Message.recipient_id == current_user.id, Message.sender_id == User.id)
        )
    ).group_by(User.id).order_by(func.max(Message.created_at).desc()).all()
    
    return render_template('messages.html', conversations=conversations)

@app.route('/messages/<int:user_id>')
@login_required
def chat(user_id):
    other_user = User.query.get_or_404(user_id)
    messages_list = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user.id, Message.recipient_id == user_id),
            and_(Message.sender_id == user_id, Message.recipient_id == current_user.id)
        )
    ).order_by(Message.created_at).all()
    
    Message.query.filter_by(sender_id=user_id, recipient_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    
    return render_template('chat.html', other_user=other_user, messages=messages_list)

@app.route('/messages/send', methods=['POST'])
@login_required
def send_message():
    recipient_id = request.form.get('recipient_id')
    content = request.form.get('content')
    
    message = Message(
        sender_id=current_user.id,
        recipient_id=recipient_id,
        content=content
    )
    db.session.add(message)
    db.session.commit()
    
    socketio.emit('new_message', {
        'id': message.id,
        'sender_id': message.sender_id,
        'sender_name': current_user.username,
        'content': message.content,
        'created_at': message.created_at.strftime('%Y-%m-%d %H:%M:%S')
    }, room=str(recipient_id))
    
    return jsonify({'success': True, 'message_id': message.id})

@app.route('/notifications')
@login_required
def get_notifications():
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(20).all()
    return jsonify([{
        'id': n.id,
        'title': n.title,
        'message': n.message,
        'type': n.type,
        'is_read': n.is_read,
        'created_at': n.created_at.strftime('%Y-%m-%d %H:%M:%S')
    } for n in notifications])

@app.route('/notifications/<int:id>/read', methods=['POST'])
@login_required
def mark_notification_read(id):
    notification = Notification.query.get_or_404(id)
    if notification.user_id == current_user.id:
        notification.is_read = True
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'success': False}), 403

@app.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'admin':
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    users = User.query.all()
    return render_template('admin_users.html', users=users)

@app.route('/admin/donations')
@login_required
def admin_donations():
    if current_user.role != 'admin':
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    donations = Donation.query.order_by(Donation.created_at.desc()).all()
    return render_template('admin_donations.html', donations=donations)

@app.route('/admin/analytics')
@login_required
def admin_analytics():
    if current_user.role != 'admin':
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    total_donations = Donation.query.count()
    completed_donations = Donation.query.filter_by(status='donated').count()
    total_users = User.query.count()
    active_requests = Request.query.filter_by(status='pending').count()
    
    donors_count = User.query.filter_by(role='donor').count()
    receivers_count = User.query.filter_by(role='receiver').count()
    volunteers_count = User.query.filter_by(role='volunteer').count()
    
    food_types = db.session.query(
        Donation.food_type, 
        func.count(Donation.id)
    ).group_by(Donation.food_type).all()
    
    return render_template('admin_analytics.html',
        total_donations=total_donations,
        completed_donations=completed_donations,
        total_users=total_users,
        active_requests=active_requests,
        donors_count=donors_count,
        receivers_count=receivers_count,
        volunteers_count=volunteers_count,
        food_types=food_types)

@app.route('/admin/user/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_user(id):
    if current_user.role != 'admin':
        return jsonify({'success': False}), 403
    
    user = User.query.get_or_404(id)
    user.active = not user.active
    db.session.commit()
    return jsonify({'success': True, 'active': user.active})

@socketio.on('connect')
def handle_connect():
    if current_user.is_authenticated:
        join_room(str(current_user.id))

@socketio.on('disconnect')
def handle_disconnect():
    pass

def check_expiry_reminders():
    with app.app_context():
        tomorrow = datetime.utcnow().date() + timedelta(days=1)
        expiring_donations = Donation.query.filter(
            Donation.expiry_date == tomorrow,
            Donation.status == 'available'
        ).all()
        
        for donation in expiring_donations:
            create_notification(
                donation.donor_id,
                'Food Expiring Soon',
                f'{donation.food_name} will expire tomorrow!',
                'expiry_reminder'
            )

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@foodconnect.com',
                role='admin',
                location='System'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)

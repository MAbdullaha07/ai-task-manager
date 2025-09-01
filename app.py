from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, date, timedelta
from wtforms import StringField, TextAreaField, SelectField, DateField, PasswordField, SubmitField, FileField
from wtforms.validators import DataRequired, Length, Email
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileRequired
import openai
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask_mail import Mail, Message
from threading import Thread
import os
from dotenv import load_dotenv
# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///task_manager.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Email configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', '587'))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')

# File upload configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'py', 'js', 'html', 'css', 'zip', 'rar'}

# Create upload directory if it doesn't exist
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Initialize extensions
db = SQLAlchemy(app)
mail = Mail(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Add custom template filter
@app.template_filter('from_json')
def from_json_filter(value):
    """Convert JSON string to Python object"""
    try:
        return json.loads(value) if value else []
    except:
        return []

# Initialize OpenAI client
openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    openai_client = openai.OpenAI(api_key=openai_api_key)
else:
    openai_client = None

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='member')  # 'leader' or 'member'
    skills = db.Column(db.Text)  # JSON string of skills
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    created_tasks = db.relationship('Task', foreign_keys='Task.created_by', backref='creator', lazy='dynamic')
    assigned_tasks = db.relationship('TaskAssignment', backref='assignee', lazy='dynamic')

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')  # pending, in_progress, submitted, completed
    priority = db.Column(db.String(20), nullable=False, default='medium')  # low, medium, high
    start_date = db.Column(db.Date, nullable=False, default=date.today)
    end_date = db.Column(db.Date, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    parent_task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=True)
    submission_notes = db.Column(db.Text, nullable=True)  # Notes from team member when submitting
    submitted_at = db.Column(db.DateTime, nullable=True)  # When task was submitted
    reviewed_at = db.Column(db.DateTime, nullable=True)  # When leader reviewed task
    
    # Relationships
    subtasks = db.relationship('Task', backref=db.backref('parent_task', remote_side=[id]), lazy='dynamic')
    assignments = db.relationship('TaskAssignment', backref='task', lazy='dynamic', cascade='all, delete-orphan')

class TaskAssignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False, default='assigned')  # assigned, accepted, in_progress, completed

class TaskSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    description = db.Column(db.Text, nullable=False)
    files = db.Column(db.Text, nullable=True)  # JSON array of uploaded file paths
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    task = db.relationship('Task', backref='submissions')
    user = db.relationship('User', backref='task_submissions')

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='chat_messages')

# Forms
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    role = SelectField('Role', choices=[('member', 'Team Member'), ('leader', 'Team Leader')], validators=[DataRequired()])
    skills = TextAreaField('Skills (comma-separated)')
    submit = SubmitField('Register')

class TaskForm(FlaskForm):
    title = StringField('Task Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Task Description', validators=[DataRequired()])
    priority = SelectField('Priority', choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')], validators=[DataRequired()])
    end_date = DateField('End Date', validators=[DataRequired()])
    submit = SubmitField('Create Task')

class TaskSubmissionForm(FlaskForm):
    description = TextAreaField('Task Completion Description', validators=[DataRequired(), Length(min=10)], render_kw={"placeholder": "Describe what you completed, any challenges faced, and provide details about your solution..."})
    files = FileField('Upload Files (Optional)', validators=[FileAllowed(ALLOWED_EXTENSIONS, 'Please upload valid files only.')], render_kw={"multiple": True})
    submit = SubmitField('Submit Task')

class ChatForm(FlaskForm):
    message = TextAreaField('Your Question', validators=[DataRequired()])
    submit = SubmitField('Ask Assistant')

# File Upload Helper Functions
def allowed_file(filename):
    """Check if the file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_files(files):
    """Save uploaded files and return list of file paths"""
    saved_files = []
    
    if not files:
        return saved_files
    
    for file in files:
        if file and file.filename != '' and allowed_file(file.filename):
            # Create unique filename
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            unique_filename = f"{timestamp}_{filename}"
            
            # Save file
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(file_path)
            saved_files.append({
                'original_name': filename,
                'saved_name': unique_filename,
                'path': file_path
            })
    
    return saved_files

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Email Helper Functions
def send_async_email(app, msg):
    """Send email asynchronously"""
    with app.app_context():
        try:
            mail.send(msg)
        except Exception as e:
            print(f"Failed to send email: {e}")

def send_email(subject, recipients, text_body, html_body=None):
    """Send email notification"""
    if not app.config['MAIL_USERNAME']:
        print("Email not configured, skipping notification")
        return
        
    msg = Message(
        subject=subject,
        recipients=recipients,
        body=text_body,
        html=html_body
    )
    Thread(target=send_async_email, args=(app, msg)).start()

def send_task_assignment_notification(task, assignee):
    """Send notification when a task is assigned to a team member"""
    subject = f"New Task Assigned: {task.title}"
    
    text_body = f"""
Hi {assignee.username},

You have been assigned a new task:

Task: {task.title}
Description: {task.description}
Priority: {task.priority.title()}
Due Date: {task.end_date.strftime('%B %d, %Y')}
Assigned by: {task.creator.username}

Please log in to the AI Task Manager to view more details and start working on this task.

Best regards,
AI Task Manager Team
"""

    html_body = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f8fafc;">
        <div style="background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
            <h2 style="color: #6366f1; margin-bottom: 20px;">🎯 New Task Assigned</h2>
            
            <p style="color: #374151; font-size: 16px; margin-bottom: 20px;">Hi {assignee.username},</p>
            
            <p style="color: #374151; margin-bottom: 20px;">You have been assigned a new task:</p>
            
            <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #1f2937; margin-bottom: 15px;">{task.title}</h3>
                <p style="color: #6b7280; margin-bottom: 10px;"><strong>Description:</strong> {task.description}</p>
                <p style="color: #6b7280; margin-bottom: 10px;"><strong>Priority:</strong> 
                    <span style="background-color: {'#ef4444' if task.priority == 'high' else '#f59e0b' if task.priority == 'medium' else '#10b981'}; color: white; padding: 4px 8px; border-radius: 4px; font-size: 12px;">
                        {task.priority.title()}
                    </span>
                </p>
                <p style="color: #6b7280; margin-bottom: 10px;"><strong>Due Date:</strong> {task.end_date.strftime('%B %d, %Y')}</p>
                <p style="color: #6b7280; margin-bottom: 0;"><strong>Assigned by:</strong> {task.creator.username}</p>
            </div>
            
            <p style="color: #374151; margin-bottom: 25px;">Please log in to the AI Task Manager to view more details and start working on this task.</p>
            
            <div style="text-align: center;">
                <a href="#" style="background-color: #6366f1; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 500;">View Task Details</a>
            </div>
            
            <p style="color: #9ca3af; font-size: 14px; margin-top: 30px; text-align: center;">Best regards,<br>AI Task Manager Team</p>
        </div>
    </div>
    """
    
    send_email(subject, [assignee.email], text_body, html_body)

def send_task_status_notification(task, status_change, updated_by):
    """Send notification when task status changes"""
    # Notify the task creator (leader) about status changes
    if task.creator and task.creator.id != updated_by.id:
        subject = f"Task Status Update: {task.title}"
        
        text_body = f"""
Hi {task.creator.username},

The status of task "{task.title}" has been updated:

New Status: {status_change.replace('_', ' ').title()}
Updated by: {updated_by.username}
Task Priority: {task.priority.title()}
Due Date: {task.end_date.strftime('%B %d, %Y')}

Please log in to the AI Task Manager to view more details.

Best regards,
AI Task Manager Team
"""

        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f8fafc;">
            <div style="background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <h2 style="color: #6366f1; margin-bottom: 20px;">📋 Task Status Update</h2>
                
                <p style="color: #374151; font-size: 16px; margin-bottom: 20px;">Hi {task.creator.username},</p>
                
                <p style="color: #374151; margin-bottom: 20px;">The status of your task has been updated:</p>
                
                <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #1f2937; margin-bottom: 15px;">{task.title}</h3>
                    <p style="color: #6b7280; margin-bottom: 10px;"><strong>New Status:</strong> 
                        <span style="background-color: {'#f59e0b' if status_change == 'pending' else '#3b82f6' if status_change == 'in_progress' else '#f59e0b' if status_change == 'submitted' else '#10b981'}; color: white; padding: 4px 8px; border-radius: 4px; font-size: 12px;">
                            {status_change.replace('_', ' ').title()}
                        </span>
                    </p>
                    <p style="color: #6b7280; margin-bottom: 10px;"><strong>Updated by:</strong> {updated_by.username}</p>
                    <p style="color: #6b7280; margin-bottom: 0;"><strong>Due Date:</strong> {task.end_date.strftime('%B %d, %Y')}</p>
                </div>
                
                <p style="color: #374151; margin-bottom: 25px;">Please log in to the AI Task Manager to view more details.</p>
                
                <div style="text-align: center;">
                    <a href="#" style="background-color: #6366f1; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 500;">View Task Details</a>
                </div>
                
                <p style="color: #9ca3af; font-size: 14px; margin-top: 30px; text-align: center;">Best regards,<br>AI Task Manager Team</p>
            </div>
        </div>
        """
        
        send_email(subject, [task.creator.email], text_body, html_body)

# AI Helper Functions
def analyze_task_with_ai(task_description, team_members):
    """Use OpenAI GPT-3.5-turbo to analyze task and suggest subtasks and assignments"""
    if not openai_client:
        print("AI analysis skipped: No API key configured")
        return None
        
    try:
        team_info = []
        for member in team_members:
            skills = json.loads(member.skills) if member.skills else []
            team_info.append({
                'name': member.username,
                'email': member.email,
                'skills': skills
            })
        
        prompt = f"""
        Analyze this task and break it down into subtasks, then suggest team member assignments based on their skills.
        
        Task Description: {task_description}
        
        Available Team Members:
        {json.dumps(team_info, indent=2)}
        
        Please provide a JSON response with this structure:
        {{
            "subtasks": [
                {{
                    "title": "Subtask title",
                    "description": "Detailed description",
                    "estimated_duration_days": 3,
                    "required_skills": ["skill1", "skill2"],
                    "suggested_assignee": "username"
                }}
            ],
            "overall_timeline": "Brief timeline overview"
        }}
        
        Consider the complexity of the task and break it into logical, manageable subtasks. Match required skills with team member skills.
        """
        
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.7
        )
        
        response_text = response.choices[0].message.content
        # Extract JSON from the response
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        json_str = response_text[start_idx:end_idx]
        
        return json.loads(json_str)
    except Exception as e:
        print(f"AI analysis error: {e}")
        return None

def get_ai_chat_response(message, user_context=None):
    """Get response from OpenAI GPT-3.5-turbo for chat assistant"""
    if not openai_client:
        return "I'm sorry, the AI assistant is not configured. Please add your OpenAI API key to the .env file."
        
    try:
        context = ""
        if user_context:
            context = f"User context: {user_context}\n\n"
        
        prompt = f"""
        {context}You are a helpful AI assistant for a task management system. 
        Answer questions about task management, project planning, team collaboration, and provide helpful advice.
        Keep responses concise and practical.
        
        User question: {message}
        """
        
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"Chat AI error: {e}")
        return "I'm sorry, I'm having trouble responding right now. Please try again later."

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/features')
def features():
    return render_template('features.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        # Check if user exists
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists')
            return render_template('register.html', form=form)
        
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists')
            return render_template('register.html', form=form)
        
        # Create new user
        if form.role.data == 'leader':
            skills_list = ['Leadership', 'Project Management']
        else:
            skills_list = [skill.strip() for skill in form.skills.data.split(',')]
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data),
            role=form.role.data,
            skills=json.dumps(skills_list)
        )
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'leader':
        # Show all tasks created by leader
        tasks = Task.query.filter_by(created_by=current_user.id, parent_task_id=None).all()
        
        # Get overdue tasks (where end_date has passed but task is not completed)
        today = date.today()
        overdue_tasks = Task.query.filter(
            Task.created_by == current_user.id,
            Task.end_date < today,
            Task.status.in_(['pending', 'in_progress', 'submitted'])
        ).all()
        
    else:
        # For team members, show task overview stats only
        assigned_task_ids = [assignment.task_id for assignment in current_user.assigned_tasks]
        if assigned_task_ids:
            tasks = Task.query.filter(Task.id.in_(assigned_task_ids)).all()
            
            # Get overdue tasks for team members
            today = date.today()
            overdue_tasks = Task.query.filter(
                Task.id.in_(assigned_task_ids),
                Task.end_date < today,
                Task.status.in_(['pending', 'in_progress', 'submitted'])
            ).all()
        else:
            tasks = []
            overdue_tasks = []
    
    return render_template('dashboard.html', tasks=tasks, overdue_tasks=overdue_tasks)

@app.route('/create_task', methods=['GET', 'POST'])
@login_required
def create_task():
    if current_user.role != 'leader':
        flash('Only team leaders can create tasks')
        return redirect(url_for('dashboard'))
    
    form = TaskForm()
    if form.validate_on_submit():
        # Create main task
        task = Task(
            title=form.title.data,
            description=form.description.data,
            priority=form.priority.data,
            end_date=form.end_date.data,
            created_by=current_user.id
        )
        db.session.add(task)
        db.session.commit()
        
        # Get team members for AI analysis
        team_members = User.query.filter_by(role='member').all()
        
        if team_members:
            # Use AI to analyze and create subtasks
            ai_analysis = analyze_task_with_ai(form.description.data, team_members)
            
            if ai_analysis and 'subtasks' in ai_analysis:
                for subtask_data in ai_analysis['subtasks']:
                    # Create subtask
                    subtask = Task(
                        title=subtask_data['title'],
                        description=subtask_data['description'],
                        priority=form.priority.data,
                        start_date=date.today(),
                        end_date=form.end_date.data,
                        created_by=current_user.id,
                        parent_task_id=task.id
                    )
                    db.session.add(subtask)
                    db.session.commit()
                    
                    # Assign to suggested team member
                    suggested_assignee = subtask_data.get('suggested_assignee')
                    if suggested_assignee:
                        assignee = User.query.filter_by(username=suggested_assignee).first()
                        if assignee:
                            assignment = TaskAssignment(
                                task_id=subtask.id,
                                user_id=assignee.id
                            )
                            db.session.add(assignment)
                            
                            # Send email notification to the assignee
                            send_task_assignment_notification(subtask, assignee)
                
                db.session.commit()
                flash(f'Task created successfully with {len(ai_analysis["subtasks"])} AI-generated subtasks!')
            else:
                flash('Task created, but AI analysis failed. Please manually create subtasks.')
        else:
            flash('Task created, but no team members available for assignment.')
        
        return redirect(url_for('dashboard'))
    
    return render_template('create_task.html', form=form)

@app.route('/task/<int:task_id>')
@login_required
def view_task(task_id):
    task = Task.query.get_or_404(task_id)
    
    # Check permissions
    if current_user.role != 'leader' and current_user.id != task.created_by:
        # Check if user is assigned to this task or any of its subtasks
        assignment = TaskAssignment.query.filter_by(task_id=task_id, user_id=current_user.id).first()
        subtask_assignment = None
        if not assignment:
            # Check if user is assigned to any subtask
            subtask_ids = [subtask.id for subtask in task.subtasks]
            if subtask_ids:
                subtask_assignment = TaskAssignment.query.filter(
                    TaskAssignment.task_id.in_(subtask_ids),
                    TaskAssignment.user_id == current_user.id
                ).first()
        
        if not assignment and not subtask_assignment:
            flash('You do not have permission to view this task')
            return redirect(url_for('dashboard'))
    
    subtasks = task.subtasks.all()
    assignments = task.assignments.all()
    
    return render_template('task_detail.html', task=task, subtasks=subtasks, assignments=assignments)

@app.route('/submit_task/<int:task_id>', methods=['POST'])
@login_required
def submit_task(task_id):
    task = Task.query.get_or_404(task_id)
    assignment = TaskAssignment.query.filter_by(task_id=task_id, user_id=current_user.id).first()
    
    if not assignment or task.status != 'in_progress':
        flash('You cannot submit this task')
        return redirect(url_for('dashboard'))
    
    # Get and validate completion description
    submission_notes = request.form.get('submission_notes', '').strip()
    if not submission_notes:
        flash('Task completion description is required before submission', 'error')
        return redirect(url_for('view_task', task_id=task_id))
    
    # Ensure minimum description length
    if len(submission_notes) < 10:
        flash('Task completion description must be at least 10 characters long', 'error')
        return redirect(url_for('view_task', task_id=task_id))
    
    old_status = task.status
    task.status = 'submitted'
    task.submission_notes = submission_notes
    task.submitted_at = datetime.utcnow()
    db.session.commit()
    
    # Send email notification for task submission
    send_task_status_notification(task, 'submitted', current_user)
    
    flash('Task submitted successfully for review', 'success')
    return redirect(url_for('view_task', task_id=task_id))

@app.route('/update_task_status/<int:task_id>/<status>')
@login_required
def update_task_status(task_id, status):
    task = Task.query.get_or_404(task_id)
    
    # Check if user can update this task
    assignment = TaskAssignment.query.filter_by(task_id=task_id, user_id=current_user.id).first()
    if not assignment and current_user.id != task.created_by:
        flash('You do not have permission to update this task')
        return redirect(url_for('dashboard'))
    
    if status in ['pending', 'in_progress', 'submitted', 'completed']:
        old_status = task.status
        task.status = status
        if status == 'completed' and current_user.id == task.created_by:
            task.reviewed_at = datetime.utcnow()
        if assignment:
            assignment.status = status
        db.session.commit()
        
        # Send email notification for status change
        if old_status != status:
            send_task_status_notification(task, status, current_user)
        
        flash(f'Task status updated to {status}')
    
    return redirect(url_for('view_task', task_id=task_id))

@app.route('/chat', methods=['GET', 'POST'])
@login_required
def chat():
    form = ChatForm()
    messages = ChatMessage.query.filter_by(user_id=current_user.id).order_by(ChatMessage.created_at.desc()).limit(10).all()
    
    if form.validate_on_submit():
        # Get user context for better AI responses
        user_tasks = Task.query.filter_by(created_by=current_user.id).count() if current_user.role == 'leader' else len([a for a in current_user.assigned_tasks])
        context = f"User role: {current_user.role}, Active tasks: {user_tasks}"
        
        # Get AI response
        ai_response = get_ai_chat_response(form.message.data, context)
        
        # Save chat message
        chat_message = ChatMessage(
            user_id=current_user.id,
            message=form.message.data,
            response=ai_response
        )
        db.session.add(chat_message)
        db.session.commit()
        
        return redirect(url_for('chat'))
    
    return render_template('chat.html', form=form, messages=messages)

@app.route('/submitted_tasks')
@login_required
def submitted_tasks():
    if current_user.role != 'leader':
        flash('Only team leaders can view submitted tasks')
        return redirect(url_for('dashboard'))
    
    # Get all submitted tasks for this leader
    submitted_tasks = Task.query.filter_by(created_by=current_user.id, status='submitted').all()
    return render_template('submitted_tasks.html', submitted_tasks=submitted_tasks)

@app.route('/my_tasks')
@login_required
def my_tasks():
    if current_user.role == 'leader':
        flash('Team leaders should use the dashboard to view tasks')
        return redirect(url_for('dashboard'))
    
    # Get assigned tasks for team member
    assigned_task_ids = [assignment.task_id for assignment in current_user.assigned_tasks]
    if assigned_task_ids:
        tasks = Task.query.filter(Task.id.in_(assigned_task_ids)).all()
    else:
        tasks = []
    
    return render_template('my_tasks.html', tasks=tasks)

@app.route('/team')
@login_required
def team():
    if current_user.role != 'leader':
        flash('Only team leaders can view team information')
        return redirect(url_for('dashboard'))
    
    team_members = User.query.filter_by(role='member').all()
    return render_template('team.html', team_members=team_members)

@app.route('/overdue_tasks')
@login_required
def overdue_tasks():
    today = date.today()
    
    if current_user.role == 'leader':
        # Show all overdue tasks created by leader
        overdue_tasks = Task.query.filter(
            Task.created_by == current_user.id,
            Task.end_date < today,
            Task.status.in_(['pending', 'in_progress', 'submitted'])
        ).order_by(Task.end_date.asc()).all()
    else:
        # For team members, show overdue assigned tasks
        assigned_task_ids = [assignment.task_id for assignment in current_user.assigned_tasks]
        if assigned_task_ids:
            overdue_tasks = Task.query.filter(
                Task.id.in_(assigned_task_ids),
                Task.end_date < today,
                Task.status.in_(['pending', 'in_progress', 'submitted'])
            ).order_by(Task.end_date.asc()).all()
        else:
            overdue_tasks = []
    
    return render_template('overdue_tasks.html', overdue_tasks=overdue_tasks)

@app.route('/submit_overdue_task/<int:task_id>', methods=['GET', 'POST'])
@login_required
def submit_overdue_task(task_id):
    task = Task.query.get_or_404(task_id)
    assignment = TaskAssignment.query.filter_by(task_id=task_id, user_id=current_user.id).first()
    
    # Check if user can submit this task
    if not assignment:
        flash('You do not have permission to submit this task')
        return redirect(url_for('overdue_tasks'))
    
    # Check if task is actually overdue
    today = date.today()
    if task.end_date >= today:
        flash('This task is not overdue')
        return redirect(url_for('my_tasks'))
    
    form = TaskSubmissionForm()
    
    if form.validate_on_submit():
        try:
            # Handle file uploads
            uploaded_files = []
            if 'files' in request.files:
                files = request.files.getlist('files')
                uploaded_files = save_uploaded_files(files)
            
            # Create task submission record
            submission = TaskSubmission(
                task_id=task_id,
                user_id=current_user.id,
                description=form.description.data,
                files=json.dumps(uploaded_files) if uploaded_files else None
            )
            db.session.add(submission)
            
            # Update task status and notes
            task.status = 'submitted'
            task.submission_notes = form.description.data
            task.submitted_at = datetime.utcnow()
            assignment.status = 'submitted'
            
            db.session.commit()
            
            # Send notification to leader
            send_task_status_notification(task, 'submitted', current_user)
            
            if uploaded_files:
                flash(f'Task submitted successfully with {len(uploaded_files)} file(s) uploaded!', 'success')
            else:
                flash('Task submitted successfully for review!', 'success')
            
            return redirect(url_for('overdue_tasks'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error submitting task: {str(e)}', 'error')
            return render_template('submit_overdue_task.html', task=task, form=form)
    
    return render_template('submit_overdue_task.html', task=task, form=form)

@app.route('/download_file/<int:submission_id>/<filename>')
@login_required
def download_file(submission_id, filename):
    """Download uploaded task files"""
    submission = TaskSubmission.query.get_or_404(submission_id)
    
    # Check permissions - only task creator or submitter can download
    if current_user.id != submission.user_id and current_user.id != submission.task.created_by:
        flash('You do not have permission to download this file')
        return redirect(url_for('dashboard'))
    
    try:
        files = json.loads(submission.files) if submission.files else []
        file_info = next((f for f in files if f['saved_name'] == filename), None)
        
        if file_info and os.path.exists(file_info['path']):
            return send_file(
                file_info['path'],
                as_attachment=True,
                download_name=file_info['original_name']
            )
        else:
            flash('File not found', 'error')
            return redirect(url_for('dashboard'))
            
    except Exception as e:
        flash(f'Error downloading file: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

# Add helper function for template to calculate days overdue
@app.template_filter('days_overdue')
def days_overdue_filter(end_date):
    """Calculate how many days a task is overdue"""
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    today = date.today()
    if end_date < today:
        return (today - end_date).days
    return 0

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

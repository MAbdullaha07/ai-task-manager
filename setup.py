#!/usr/bin/env python3
"""
AI Task Manager Setup Script
This script helps set up the AI Task Manager application
"""

import os
import sys
import subprocess
import secrets
from pathlib import Path

def create_env_file():
    """Create .env file with necessary configuration"""
    env_content = f"""# AI Task Manager Configuration
ANTHROPIC_API_KEY=your_claude_api_key_here
SECRET_KEY={secrets.token_hex(32)}
DATABASE_URL=sqlite:///task_manager.db
FLASK_ENV=development
FLASK_DEBUG=True
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Created .env file")
    print("⚠️  Please add your Claude API key to the .env file")

def install_requirements():
    """Install Python requirements"""
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Installed Python requirements")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False
    return True

def create_database():
    """Initialize the database"""
    try:
        from app import app, db
        with app.app_context():
            db.create_all()
        print("✅ Database initialized")
    except Exception as e:
        print(f"❌ Failed to create database: {e}")
        return False
    return True

def main():
    print("🚀 Setting up AI Task Manager...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path('app.py').exists():
        print("❌ Please run this script from the ai-task-manager directory")
        sys.exit(1)
    
    # Create .env file
    if not Path('.env').exists():
        create_env_file()
    else:
        print("✅ .env file already exists")
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed during requirements installation")
        sys.exit(1)
    
    # Create database
    if not create_database():
        print("❌ Setup failed during database creation")
        sys.exit(1)
    
    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print()
    print("Next steps:")
    print("1. Add your Claude API key to the .env file")
    print("2. Run the application with: python app.py")
    print("3. Open http://localhost:5000 in your browser")
    print("4. Register as a 'Team Leader' to create tasks")
    print("5. Register team members with 'Team Member' role")
    print()
    print("Happy task managing! 🎯")

if __name__ == '__main__':
    main()

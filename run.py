#!/usr/bin/env python3
"""
Simple script to run the AI Task Manager application
"""

from app import app

if __name__ == '__main__':
    print("🚀 Starting AI Task Manager...")
    print("📱 Access the application at: http://localhost:5000")
    print("⚠️  Make sure to add your Claude API key to the .env file for AI features")
    print("-" * 60)
    
    app.run(debug=True, host='127.0.0.1', port=5000)

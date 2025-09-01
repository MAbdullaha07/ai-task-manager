# 🤖 AI Task Manager

[![Python](https://img.shields.io/badge/python-v3.7+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/flask-v2.3+-green.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🌟 Overview

AI Task Manager is an intelligent web application that revolutionizes project management by leveraging OpenAI's GPT API to automate task breakdown and assignment. Built with Python and Flask, it enables team leaders to describe high-level tasks that are automatically divided into actionable subtasks and intelligently assigned to team members based on their skills and expertise.

## ✨ Features

- **🧠 AI-Powered Task Division**: Automatically break down complex tasks into manageable subtasks using OpenAI GPT
- **🎯 Smart Assignment**: Intelligently matches team members to tasks based on their skills and availability
- **📊 Real-time Progress Monitoring**: Track task progress from inception to completion with detailed dashboards
- **💬 AI Chat Assistant**: Get instant help and answers for project management queries
- **📧 Email Notifications**: Automated notifications for task assignments and updates (optional)
- **📱 SMS Alerts**: Twilio integration for SMS notifications (optional)
- **📎 File Attachments**: Upload and manage task-related files and documents
- **👥 Role-based Access**: Separate interfaces for team leaders and members
- **📈 Analytics Dashboard**: Visualize team productivity and task completion rates

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Git (for version control)
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ai-task-manager.git
   cd ai-task-manager
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env with your actual values
   # Required: Add your OpenAI API key
   # Required: Generate a secure secret key
   ```

5. **Initialize the database**:
   ```bash
   python -c "from app import app, db; app.app_context().push(); db.create_all()"
   ```

6. **Run the application**:
   ```bash
   python run.py
   ```
   
   Visit [http://localhost:5000](http://localhost:5000) to access the application.

## 🎮 Usage

### For Team Leaders
1. **Register** as a Team Leader
2. **Create Tasks** - Describe your project goals in natural language
3. **Review AI Suggestions** - The AI will break down tasks and suggest assignments
4. **Monitor Progress** - Track team progress through the dashboard
5. **Review Submissions** - Evaluate completed work and provide feedback

### For Team Members
1. **Register** as a Team Member and specify your skills
2. **View Assignments** - See tasks assigned to you based on your expertise
3. **Update Progress** - Mark tasks as in-progress or completed
4. **Submit Work** - Provide descriptions and upload files when completing tasks
5. **Use Chat Assistant** - Get help with project-related questions

## 🛠️ Configuration

### Required Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key for AI functionality | Yes |
| `SECRET_KEY` | Flask secret key for session security | Yes |
| `DATABASE_URL` | Database connection string | Yes |

### Optional Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Flask environment mode | `development` |
| `FLASK_DEBUG` | Enable debug mode | `True` |
| `MAIL_SERVER` | SMTP server for emails | `smtp.gmail.com` |
| `MAIL_PORT` | SMTP port | `587` |
| `MAIL_USERNAME` | Email username | - |
| `MAIL_PASSWORD` | Email password/app password | - |

## 🏗️ Project Structure

```
ai-task-manager/
├── app.py              # Main Flask application
├── run.py              # Application entry point
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore rules
├── README.md           # Project documentation
├── templates/          # HTML templates
├── uploads/            # User-uploaded files
├── instance/           # Flask instance folder
└── __pycache__/        # Python cache files
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔧 Troubleshooting

### Common Issues

- **OpenAI API Key Error**: Make sure your API key is valid and has sufficient credits
- **Database Issues**: Try deleting the database file and reinitializing
- **Email Not Working**: Check your email credentials and enable "Less secure apps" or use App Passwords for Gmail

### Support

If you encounter any issues, please:
1. Check the troubleshooting section above
2. Search existing issues on GitHub
3. Create a new issue with detailed information about the problem

## 🚀 Deployment

For production deployment, consider:
- Using a production WSGI server like Gunicorn
- Configuring a production database (PostgreSQL, MySQL)
- Setting up proper logging and monitoring
- Implementing additional security measures
- Using environment-specific configuration files

## 👨‍💻 Author

**Muhammad Abdullah** - AI/ML Engineer
- Specialized in AI-powered applications and machine learning solutions
- Expert in Python, Flask, and OpenAI API integration
- Passionate about creating intelligent automation tools

---

**Built with ❤️ using Flask and OpenAI**

# Contributing to AI Task Manager

Thank you for considering contributing to AI Task Manager! This document provides guidelines for contributing to the project.

## 🤝 How to Contribute

### Reporting Issues

1. **Search existing issues** first to avoid duplicates
2. **Use the issue template** if available
3. **Provide detailed information** including:
   - Steps to reproduce the issue
   - Expected vs actual behavior
   - Screenshots if applicable
   - Environment details (OS, Python version, etc.)

### Suggesting Features

1. **Check existing feature requests** to avoid duplicates
2. **Open an issue** with the "enhancement" label
3. **Describe the feature** in detail:
   - What problem does it solve?
   - How would it work?
   - Any implementation ideas?

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Write tests** if applicable
5. **Ensure code quality**:
   - Follow PEP 8 style guidelines
   - Add docstrings to functions and classes
   - Keep functions focused and small
6. **Commit your changes** with descriptive messages:
   ```bash
   git commit -m "feat: add user role management feature"
   ```
7. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
8. **Open a Pull Request**

## 📝 Code Style Guidelines

### Python Code Style
- Follow [PEP 8](https://pep8.org/) style guidelines
- Use meaningful variable and function names
- Add docstrings to all public functions and classes
- Maximum line length of 88 characters (Black formatter default)

### HTML/CSS Style
- Use proper indentation (2 spaces for HTML/CSS)
- Follow semantic HTML principles
- Use consistent naming for CSS classes
- Keep CSS organized and well-commented

### JavaScript Style
- Use ES6+ features where appropriate
- Use consistent indentation (2 spaces)
- Add comments for complex logic
- Follow modern JavaScript best practices

## 🧪 Testing

- Write unit tests for new features
- Ensure all existing tests pass
- Test your changes locally before submitting
- Include integration tests when appropriate

## 📋 Pull Request Process

1. **Update documentation** if your changes affect it
2. **Add tests** for new functionality
3. **Ensure all checks pass** (tests, linting, etc.)
4. **Request review** from maintainers
5. **Address feedback** promptly and professionally
6. **Squash commits** if requested before merging

## 🔧 Development Setup

1. **Clone your fork**:
   ```bash
   git clone https://github.com/yourusername/ai-task-manager.git
   cd ai-task-manager
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**:
   ```bash
   python -c "from app import app, db; app.app_context().push(); db.create_all()"
   ```

## 🎯 Areas for Contribution

We especially welcome contributions in these areas:

- **UI/UX Improvements**: Make the interface more intuitive and user-friendly
- **Performance Optimization**: Improve application speed and efficiency
- **Testing**: Add more comprehensive test coverage
- **Documentation**: Improve existing docs or add new ones
- **Mobile Responsiveness**: Enhance mobile experience
- **Accessibility**: Make the app more accessible to users with disabilities
- **Internationalization**: Add support for multiple languages

## 📞 Getting Help

- **Discord/Slack**: Join our community chat (if available)
- **GitHub Issues**: Ask questions by opening an issue
- **Email**: Contact maintainers directly (if urgent)

## 🏷️ Commit Message Format

Use conventional commit format:

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

Example:
```
feat: add email notification system for task assignments

- Implement SMTP configuration
- Add email templates for notifications
- Include user preference settings
- Add tests for email functionality

Closes #123
```

## 📄 License

By contributing to AI Task Manager, you agree that your contributions will be licensed under the MIT License.

## 🙏 Recognition

All contributors will be recognized in our README.md file. Thank you for making AI Task Manager better!

---

**Happy Contributing!** 🚀

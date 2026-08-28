# Contributing to Backchannel AI

Thank you for your interest in contributing to Backchannel AI! This document provides guidelines and instructions for contributing.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- A clear, descriptive title
- Steps to reproduce the issue
- Expected vs. actual behavior
- Your environment (OS, Python version, audio device)
- Relevant log output (use `LOG_LEVEL=DEBUG`)

### Suggesting Enhancements

Enhancement suggestions are welcome! Please include:
- Clear description of the enhancement
- Use cases and benefits
- Potential implementation approach
- Any drawbacks or considerations

### Pull Requests

1. **Fork the repository** and create a feature branch
2. **Make your changes** with clear, focused commits
3. **Test thoroughly** on your local setup
4. **Update documentation** if needed
5. **Submit a pull request** with a clear description

## 🏗️ Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/backchannel-ai
cd backchannel-ai

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install black flake8 pytest

# Copy environment template
cp .env.example .env
# Edit .env with your settings
```

## 📝 Code Style

- **Python**: Follow PEP 8 guidelines
- **Formatting**: Use `black` for consistent formatting
- **Linting**: Run `flake8` before committing
- **Type Hints**: Use type hints where possible
- **Docstrings**: Add docstrings for classes and non-trivial functions

### Format Code

```bash
# Format with black
black backend/

# Check with flake8
flake8 backend/ --max-line-length=100
```

## 🧪 Testing

While we don't have a comprehensive test suite yet, please:
- Test your changes manually with real audio
- Verify the feature works across different scenarios
- Check error handling and edge cases
- Test on different platforms if possible

### Manual Testing Checklist

- [ ] Audio capture works correctly
- [ ] Transcription is accurate
- [ ] Questions are detected properly
- [ ] Answers are relevant and concise
- [ ] WebSocket connection is stable
- [ ] Phone interface works smoothly
- [ ] Auto-speak functions correctly
- [ ] VAD pauses processing when speaking

## 🎯 Areas for Contribution

### High Priority

- **Testing**: Add unit tests and integration tests
- **Documentation**: Improve setup guides for different platforms
- **Error Handling**: Make the system more resilient
- **Performance**: Optimize audio processing and transcription

### Medium Priority

- **Features**: Multi-language support, answer history, confidence scoring
- **UI/UX**: Enhanced mobile interface, dark mode, better notifications
- **Integration**: Calendar sync, meeting platform plugins
- **Deployment**: Docker support, cloud deployment guides

### Nice to Have

- **Answer Caching**: Store and reuse similar answers
- **Learning**: Improve based on user feedback
- **Analytics**: Usage statistics and insights
- **Mobile Apps**: Native iOS/Android versions

## 🔄 Development Workflow

1. **Create an issue** describing what you plan to work on
2. **Get feedback** from maintainers before starting large changes
3. **Create a feature branch** from `main`
4. **Make focused commits** with clear messages
5. **Push your branch** and open a pull request
6. **Respond to feedback** and iterate as needed

## 📋 Commit Messages

Use clear, descriptive commit messages:

```
feat: add multi-language support for transcription
fix: resolve WebSocket reconnection issue
docs: update setup guide for Windows users
refactor: simplify audio capture logic
test: add tests for question detection
```

Prefixes:
- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `refactor:` - Code refactoring
- `test:` - Adding tests
- `chore:` - Maintenance tasks

## 🏷️ Pull Request Template

When creating a PR, please include:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How has this been tested?

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tested locally
- [ ] No new warnings or errors
```

## 🤔 Questions?

If you have questions about contributing:
- Check existing issues and discussions
- Create a new issue with the "question" label
- Reach out to maintainers

## 📜 Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the community
- Show empathy towards others

## 🎉 Recognition

Contributors will be recognized in the project README and release notes.

---

Thank you for contributing to Backchannel AI! 🙏

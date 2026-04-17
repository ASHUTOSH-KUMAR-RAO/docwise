# 🤝 Contributing to RAG Document Q&A

Thank you for considering contributing to this project! All contributions — bug fixes, new features, documentation improvements, or suggestions — are welcome.

---

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Pull Request Guidelines](#pull-request-guidelines)
- [Coding Standards](#coding-standards)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

---

## 📜 Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for everyone. Be kind, constructive, and professional in all interactions.

---

## 🚀 Getting Started

1. **Fork** the repository on GitHub
2. **Clone** your fork locally:

```bash
git clone https://github.com/your-username/rag-document-qa.git
cd rag-document-qa
```

3. **Create** the conda environment:

```bash
conda env create -f environment.yml
conda activate rag-qa
pip install -r requirements.txt
```

4. **Create** a new branch for your changes:

```bash
git checkout -b feature/your-feature-name
```

---

## 🛠️ How to Contribute

### Bug Fixes
- Check the [Issues](https://github.com/your-username/rag-document-qa/issues) page first to see if it's already reported
- If not, open a new issue describing the bug before submitting a fix

### New Features
- Open an issue first to discuss the feature before writing code
- Keep features focused and minimal — one feature per pull request

### Documentation
- Fix typos, improve clarity, or add missing documentation
- Documentation improvements are always welcome

---

## ✅ Pull Request Guidelines

1. Make sure your branch is up to date with `main`:

```bash
git pull origin main
```

2. Keep your changes focused — one pull request per feature or fix
3. Write clear and descriptive commit messages:

```
✅ Good:  "Add support for TXT file loading"
❌ Bad:   "fixed stuff"
```

4. Test your changes locally before submitting:

```bash
streamlit run app.py
```

5. Update `CHANGELOG.md` with a brief description of your changes under the `[Unreleased]` section
6. Submit your pull request with a clear title and description

---

## 🧹 Coding Standards

- Follow **PEP 8** style guidelines
- Use **type hints** for all function arguments and return values
- Write **docstrings** for all functions and classes
- Keep functions small and focused — one responsibility per function
- Use meaningful variable and function names

---

## 🐛 Reporting Bugs

When reporting a bug, please include:

- A clear and descriptive title
- Steps to reproduce the issue
- Expected behavior vs actual behavior
- Your environment details:
  - OS (Windows / Mac / Linux)
  - Python version
  - Conda environment details (`conda list`)
- Any relevant error messages or screenshots

---

## 💡 Suggesting Features

When suggesting a new feature, please include:

- A clear description of the feature
- The problem it solves or the value it adds
- Any examples or references that might help explain the idea

---

## 📝 License

By contributing to this project, you agree that your contributions will be licensed under the [MIT License](LICENSE).

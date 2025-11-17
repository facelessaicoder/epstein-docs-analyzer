# Contributing to Epstein Document Analyzer

Thank you for your interest in contributing! This project welcomes contributions from everyone.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Set up the development environment** (see [SETUP.md](SETUP.md))
4. **Create a branch** for your changes
5. **Make your changes** and test them
6. **Submit a pull request**

## Development Workflow

### Running the Project Locally

```bash
# Copy environment variables
cp .env.example .env

# Edit .env with your settings
# Minimal setup: just set DOCUMENTS_PATH to an empty directory for testing

# Start all services
docker-compose up -d

# Start documentation site
cd docusaurus
npm install
npm start
```

### Code Style

- **Python**: Follow PEP 8 guidelines
- **TypeScript/React**: Follow the existing code style in the project
- **Documentation**: Use clear, concise language with code examples

### Commit Messages

Write clear commit messages that explain what and why:

```
Add semantic search endpoint to API

- Implements POST /search/semantic with Pydantic validation
- Returns mock results for frontend testing
- Includes CORS configuration for localhost:3000
```

## Session Documentation Approach

This project uses a unique **session-based documentation** approach inspired by "vibe coding." Each major feature or change gets its own session documentation under `docusaurus/sessions/`.

### Creating a New Session

When implementing a significant feature:

1. **Create session directory**: `docusaurus/sessions/session-YYYY-MM-DD-HHMM/`
2. **Required files**:
   - `README.md` - Session overview and goals
   - `task-breakdown.md` - Detailed task hierarchy
   - `mvc-architecture.md` - Model-View-Controller analysis
   - `code-snippets.md` - Before/after code with explanations
   - `diagrams/` - Mermaid diagrams (architecture, data-flow, sequence)

See existing sessions in `docusaurus/sessions/` for examples.

### Why Session Docs?

- ✅ Clear audit trail of all changes
- ✅ Easy to understand why decisions were made
- ✅ Helps onboard new contributors
- ✅ Creates reusable patterns
- ✅ Facilitates code review

## Areas for Contribution

### High Priority

1. **Complete the API implementation** (session-2025-01-17-1115)
   - Build FastAPI endpoints with mock data
   - See session docs for complete plan

2. **Database setup** (Phase 2)
   - PostgreSQL with pgvector extension
   - Migration scripts
   - Connection pooling

3. **File ingestion service** (Phase 3)
   - Multi-format file detection
   - Metadata extraction
   - Queue-based processing

### Medium Priority

4. **Testing**
   - Unit tests for API endpoints
   - Integration tests for services
   - Frontend component tests

5. **Documentation**
   - API documentation improvements
   - Architecture diagrams
   - Deployment guides

### Lower Priority

6. **UI/UX improvements**
   - Dark mode enhancements
   - Mobile responsiveness
   - Accessibility improvements

7. **Performance optimization**
   - Query optimization
   - Caching strategies
   - Batch processing improvements

## Pull Request Guidelines

### Before Submitting

- [ ] Code follows project style guidelines
- [ ] Tests pass (if tests exist)
- [ ] Documentation updated (if applicable)
- [ ] Commit messages are clear
- [ ] PR description explains what and why

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Refactoring
- [ ] Performance improvement

## Testing
How did you test these changes?

## Session Documentation
- [ ] Created session docs (if major feature)
- [ ] Updated existing docs (if applicable)
- [ ] N/A (minor change)

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
```

## Testing

### Running Tests

```bash
# API tests (when implemented)
cd services/api
pytest

# Frontend tests (when implemented)
cd docusaurus
npm test
```

### Manual Testing

1. **Start all services**: `docker-compose up -d`
2. **Test API endpoints**: `curl http://localhost:8000/health`
3. **Test UI**: Navigate to `http://localhost:3000`
4. **Check logs**: `docker-compose logs -f api`

## Getting Help

- **Documentation**: Check `docusaurus/docs/` for guides
- **Session Docs**: Review existing sessions for implementation patterns
- **Issues**: Open a GitHub issue for questions or bugs
- **Discussions**: Use GitHub Discussions for general questions

## Code of Conduct

This project follows a simple code of conduct:

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Assume good intentions

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Recognition

All contributors will be recognized in the project documentation and release notes.

Thank you for helping make this project better!

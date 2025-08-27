# 🚀 AI-Powered Project Management SaaS

A cutting-edge SaaS application that combines multi-agent AI systems with gamified project management to deliver intelligent, automated project optimization.

## ✨ Features

- **🤖 Multi-Agent AI System**: Claude Coder and Gemini Strategist working together
- **🎮 Gamified Experience**: Achievement system and progress tracking
- **📊 Smart Analytics**: Bottleneck prediction and performance insights
- **⚡ Real-time Updates**: WebSocket-powered live updates
- **🎨 Modern UI**: Beautiful, responsive React frontend
- **🔒 Secure Authentication**: JWT-based user management

## 🏗️ Architecture

```
├── Backend (FastAPI + Python)
│   ├── Multi-Agent System
│   ├── Database (SQLAlchemy)
│   ├── WebSocket Server
│   └── AI Integration (Claude + Gemini)
├── Frontend (React + Vite)
│   ├── Dashboard
│   ├── Project Management
│   ├── AI Insights Panel
│   └── Gamification System
└── Infrastructure
    ├── Redis (Caching)
    ├── PostgreSQL (Database)
    └── Message Broker
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- PostgreSQL (optional, SQLite for development)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd ai-powered-saas
   ```

2. **Set up Python environment**
   ```bash
   python -m venv mas_env
   mas_env\Scripts\activate  # Windows
   # or
   source mas_env/bin/activate  # Linux/Mac
   pip install -r requirements.txt
   ```

3. **Set up Frontend**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. **Configure environment**
   ```bash
   cp config.py.example config.py
   # Edit config.py with your API keys
   ```

5. **Run the application**
   ```bash
   python run_saas.py
   ```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Default Login**: demo / demo123

## 🤖 AI Agents

### Claude Coder
- Generates production-ready code
- Implements architectural plans
- Provides code reviews and optimizations

### Gemini Strategist
- Creates system architecture
- Plans project structure
- Provides strategic guidance

## 🎮 Gamification Features

- **Achievement System**: Unlock badges for milestones
- **Progress Tracking**: Visual progress indicators
- **Leaderboards**: Team performance rankings
- **Rewards**: Points and recognition system

## 📁 Project Structure

```
├── agents/                 # AI Agent implementations
├── frontend/              # React frontend application
├── aip_framework/         # Agent Interaction Protocol
├── api.py                 # FastAPI backend
├── database.py            # Database models and setup
├── run_saas.py           # Main application runner
└── requirements.txt      # Python dependencies
```

## 🔧 Configuration

Create a `config.py` file with your API keys:

```python
# AI API Keys
ANTHROPIC_API_KEY = "your-claude-api-key"
GOOGLE_API_KEY = "your-gemini-api-key"

# Database
DATABASE_URL = "sqlite:///./saas.db"  # or PostgreSQL URL

# Redis
REDIS_URL = "redis://localhost:6379"
```

## 🧪 Testing

```bash
# Run backend tests
python -m pytest tests/

# Run frontend tests
cd frontend
npm test
```

## 📊 API Documentation

Once running, visit http://localhost:8000/docs for interactive API documentation.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/ai-powered-saas/issues)
- **Documentation**: [Wiki](https://github.com/your-username/ai-powered-saas/wiki)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/ai-powered-saas/discussions)

## 🚀 Deployment

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed deployment instructions.

---

**Built with ❤️ using FastAPI, React, and AI**
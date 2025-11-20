<div align="center">

# 🌱 Habit Agent (HabitCoach AI) 🤖

### *AI-Powered Habit Tracking with Reinforcement Learning*

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-19-61DAFB.svg?logo=react)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg?logo=typescript)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-4EA94B.svg?logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**An intelligent habit coaching platform combining UCB1 contextual bandits, LangGraph context parsing, and Gemini LLM for personalized behavior change interventions.**

[Features](#-features) • [Demo](#-screenshots) • [Installation](#-installation) • [Architecture](#-architecture) • [API](#-api-reference) • [Contributing](#-contributing)

</div>

---

## 🎯 Overview

Habit Agent is a full-stack application that leverages reinforcement learning to provide personalized habit coaching. Unlike traditional habit trackers, our AI coach learns from your interactions and adapts its coaching style to maximize your success.

### 🏆 Key Highlights

| Feature | Description |
|---------|-------------|
| � **Smart RL Agent** | UCB1 contextual bandit balances exploration & exploitation across 10 coaching actions |
| 💬 **Natural Language** | Gemini LLM generates human-like, contextual coaching messages |
| � **Adaptive Learning** | System learns from progress logs and adjusts coaching strategy |
| 🔐 **Secure Auth** | JWT-based authentication with HTTP-only cookies and refresh tokens |
| ⚡ **Modern Stack** | React 19, TypeScript, FastAPI, MongoDB - full type safety end-to-end |
| 📊 **Rich Analytics** | Track action performance, rewards, streaks, and coaching effectiveness |

---

## ✨ Features

### 👤 User Management
- **Secure Authentication**: JWT-based auth with HTTP-only cookies
- **Token Refresh**: Automatic session management with refresh tokens
- **Protected Routes**: Frontend route guards with Zustand state management

### 🎯 Habit Tracking
- **Full CRUD Operations**: Create, read, update, delete habits
- **Rich Metadata**: Set goals, categories, time preferences, and custom settings
- **Smart Status**: Active/inactive habit states with soft delete

### 📝 Progress Logging
- **Daily Check-ins**: Track completion, sentiment, and detailed notes
- **Streak Tracking**: Automatic streak calculation and maintenance
- **Sentiment Analysis**: Log how you feel (motivated, neutral, struggling, accomplished)
- **Historical Data**: View complete progress history per habit

### 🤖 AI Coach (RL-Powered)
- **10 Coaching Actions**:
  - 🔔 **Reminders**: Gentle nudges to maintain habits
  - 💡 **Tips**: Practical, actionable advice
  - ✨ **Quotes**: Inspirational motivation
  - 🎉 **Celebrations**: Recognize achievements and streaks
  - 🤔 **Reflections**: Thought-provoking questions
  - ⚖️ **Load Reduction**: Suggest lowering goals when struggling
  - 🔄 **Easy Variants**: Offer simpler alternatives
  - 🤫 **Strategic Silence**: Minimal intervention when appropriate
  - 📊 **Dashboard Notifications**: Direct users to insights
  - ⏰ **Scheduled Reminders**: Future check-ins

- **Context-Aware**: Considers current streak, sentiment, intent, time of day, and recent progress
- **Learning System**: UCB1 algorithm learns which actions work best for you
- **Natural Messages**: Gemini LLM generates personalized, human-like responses

### 📊 Analytics & Insights
- **RL Statistics**: View action performance, average rewards, interaction counts
- **Best Actions**: See which coaching strategies work best for each habit
- **Interaction History**: Complete log of AI coach interactions and outcomes
- **Visual Dashboards**: Track progress, streaks, and completion rates

---

## 🚀 Quick Start

### Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.9+ | Backend runtime |
| Node.js | 18+ | Frontend runtime |
| pnpm | Latest | Package manager (recommended) |
| MongoDB | 4.4+ | Database |

### 🔧 Backend Setup

```bash
# Navigate to API directory
cd api

# Create environment file from template
cp .env.sample .env

# Edit .env and add your keys:
# - MONGO_URI=mongodb://localhost:27017
# - MONGO_DB_NAME=habit_agent
# - JWT_SECRET_KEY=your_secret_key_here
# - GEMINI_API_KEY=your_gemini_api_key
# - FRONTEND_URL=http://localhost:5173

# Install Python dependencies
pip install -r requirements.txt
# OR if using poetry:
# poetry install

# Start the FastAPI server
uvicorn app.main:app --reload --port 8080
```

**Backend will be available at:** `http://localhost:8080`
**API docs (Swagger):** `http://localhost:8080/docs`

### 💻 Frontend Setup

```bash
# Navigate to web directory
cd web

# Install dependencies
pnpm install

# (Optional) Configure API base URL in .env:
# VITE_API_BASE_URL=http://localhost:8080/api/v1

# Start development server
pnpm dev
```

**Frontend will be available at:** `http://localhost:5173`

### 🎬 First Run

1. **Start MongoDB** (if not already running)
   ```bash
   mongod
   ```

2. **Open** `http://localhost:5173` in your browser

3. **Sign up** for a new account

4. **Create your first habit** (e.g., "Morning Exercise")

5. **Log some progress** to build context

6. **Chat with the AI coach** and watch it learn your preferences!

---

## 🖼️ Screenshots

*Coming soon! Contribute screenshots of the dashboard, chat interface, and analytics.*

---

## 🏗️ Architecture

### Tech Stack

<div align="center">

| Layer | Technologies |
|-------|-------------|
| **Frontend** | ![React](https://img.shields.io/badge/-React-61DAFB?logo=react&logoColor=white) ![TypeScript](https://img.shields.io/badge/-TypeScript-3178C6?logo=typescript&logoColor=white) ![Vite](https://img.shields.io/badge/-Vite-646CFF?logo=vite&logoColor=white) ![TailwindCSS](https://img.shields.io/badge/-Tailwind-06B6D4?logo=tailwindcss&logoColor=white) |
| **Backend** | ![FastAPI](https://img.shields.io/badge/-FastAPI-009688?logo=fastapi&logoColor=white) ![Python](https://img.shields.io/badge/-Python-3776AB?logo=python&logoColor=white) ![Pydantic](https://img.shields.io/badge/-Pydantic-E92063?logo=pydantic&logoColor=white) |
| **Database** | ![MongoDB](https://img.shields.io/badge/-MongoDB-47A248?logo=mongodb&logoColor=white) ![Beanie ODM](https://img.shields.io/badge/-Beanie-4EA94B) |
| **AI/ML** | ![Google Gemini](https://img.shields.io/badge/-Gemini-8E75B2?logo=google&logoColor=white) ![LangGraph](https://img.shields.io/badge/-LangGraph-1C3C3C) UCB1 RL |
| **Auth** | ![JWT](https://img.shields.io/badge/-JWT-000000?logo=jsonwebtokens&logoColor=white) HTTP-only Cookies |

</div>

### System Flow

```mermaid
graph LR
    A[User Input] --> B[Chat UI]
    B --> C[rlService]
    C --> D[Backend API]
    D --> E[LangGraph Parser]
    E --> F[RLContext]
    F --> G[UCB1 Agent]
    G --> H[Action Selection]
    H --> I[Gemini LLM]
    I --> J[Generated Message]
    J --> K[Display to User]
    L[Progress Log] --> M[Reward Service]
    M --> N[Update RL Stats]
    N --> G
```

### Request Flow Detailed

1. **User sends message** → Chat UI (`Chat.tsx`)
2. **Frontend calls** → `rlService.chatWithCoach()` with user message, user ID, habit ID
3. **Backend receives** → `/chat/recommend` endpoint
4. **LangGraph parses** → Extracts intent, sentiment, context from message
5. **RL Agent decides** → UCB1 selects best action based on context and history
6. **Action Handler** → Gemini generates personalized message for selected action
7. **Response sent** → Frontend displays message with action badge
8. **User logs progress** → Progress service saves completion status
9. **Reward computed** → Based on completion, sentiment, and timing
10. **Agent learns** → Updates action statistics and improves future decisions

### Project Structure

```
habit-agent/
├── api/                          # FastAPI Backend
│   ├── app/
│   │   ├── main.py              # Application entry point
│   │   ├── config.py            # Settings & environment
│   │   ├── database.py          # MongoDB connection
│   │   ├── models/              # Beanie ODM models
│   │   │   ├── users.py
│   │   │   ├── habits.py
│   │   │   ├── progress_logs.py
│   │   │   ├── interactions.py
│   │   │   └── rl_stats.py
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   │   ├── auth_schemas.py
│   │   │   ├── habit_schemas.py
│   │   │   ├── progress_schemas.py
│   │   │   └── rl_schemas.py
│   │   ├── services/            # Business logic
│   │   │   ├── auth_service.py
│   │   │   ├── habit_service.py
│   │   │   ├── rl_agent.py      # 🧠 UCB1 implementation
│   │   │   ├── langraph_service.py  # 🔍 Context parsing
│   │   │   ├── action_handler.py    # 🎭 Action execution
│   │   │   └── reward_service.py    # 🎯 Reward computation
│   │   ├── controllers/         # API endpoints
│   │   │   ├── auth_controller.py
│   │   │   ├── habit_controller.py
│   │   │   ├── chat_controller.py   # 💬 AI coach endpoints
│   │   │   └── rl_controller.py     # 📊 RL stats endpoints
│   │   └── middleware/          # Auth, CORS, error handling
│   └── pyproject.toml
│
└── web/                          # React Frontend
    ├── src/
    │   ├── pages/               # Page components
    │   │   ├── Landing.tsx
    │   │   ├── Dashboard.tsx
    │   │   ├── Habits.tsx
    │   │   ├── Progress.tsx
    │   │   ├── Chat.tsx         # 💬 AI coach UI
    │   │   └── Analytics.tsx
    │   ├── components/          # Reusable components
    │   │   ├── ui/             # shadcn/ui components
    │   │   └── layout/         # Layout components
    │   ├── services/api/        # API client layer
    │   │   ├── client.ts
    │   │   ├── authService.ts
    │   │   ├── habitService.ts
    │   │   └── rlService.ts     # 🤖 RL endpoints
    │   ├── types/              # TypeScript interfaces
    │   │   ├── auth.ts
    │   │   ├── habit.ts
    │   │   ├── progress.ts
    │   │   └── rl.ts           # 🧠 RL types
    │   └── store/              # State management
    │       └── authStore.ts    # Zustand auth store
    └── package.json
```

### Key Components

#### Backend Services

| Service | Responsibility |
|---------|----------------|
| `langraph_service.py` | Parse user messages into structured RLContext using LangGraph |
| `rl_agent.py` | UCB1 contextual bandit - selects optimal coaching actions |
| `action_handler.py` | Executes selected actions and generates messages via Gemini |
| `reward_service.py` | Computes delayed rewards from progress logs |
| `auth_service.py` | JWT token generation, password hashing, authentication |
| `habit_service.py` | Habit CRUD operations and business logic |

#### Frontend Services

| Service | Responsibility |
|---------|----------------|
| `authService.ts` | Login, signup, logout, token refresh |
| `habitService.ts` | Habit CRUD API calls |
| `progressService.ts` | Progress logging and retrieval |
| `rlService.ts` | AI coach chat and RL statistics |

---

## 📡 API Reference

Base URL: `/api/v1`

### 🔐 Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/auth/signup` | Register new user | ❌ |
| `POST` | `/auth/login` | Login (sets HTTP-only cookie) | ❌ |
| `POST` | `/auth/logout` | Logout and clear cookies | ✅ |
| `POST` | `/auth/refresh` | Refresh access token | ✅ |
| `GET` | `/auth/me` | Get current user profile | ✅ |

### 🎯 Habits

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/habit/create` | Create a new habit | ✅ |
| `GET` | `/habit/list/{user_id}` | List all habits for user | ✅ |
| `GET` | `/habit/{habit_id}` | Get habit details | ✅ |
| `PUT` | `/habit/{habit_id}` | Update habit | ✅ |
| `DELETE` | `/habit/{habit_id}` | Delete/deactivate habit | ✅ |

### 📝 Progress

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/progress/log` | Log daily progress | ✅ |
| `GET` | `/progress/{habit_id}` | Get habit progress logs | ✅ |
| `GET` | `/progress/recent/{user_id}` | Get recent progress across habits | ✅ |

### 🤖 AI Coach & RL

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/chat` | Parse user message into context | ✅ |
| `POST` | `/chat/recommend` | Get AI recommendation + message | ✅ |
| `GET` | `/rl/stats/{habit_id}` | Get RL statistics for habit | ✅ |
| `GET` | `/rl/interactions/{habit_id}` | Get interaction history | ✅ |
| `POST` | `/rl/feedback` | Provide manual feedback (testing) | ✅ |

### 📊 Analytics

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/stats/{habit_id}` | Get aggregated statistics | ✅ |

**Interactive API Documentation:** Visit `http://localhost:8080/docs` when running the backend.

---

## 🧠 Reinforcement Learning System

### UCB1 Contextual Bandit

The system uses **Upper Confidence Bound (UCB1)** algorithm to select coaching actions:

```
UCB Score = mean_reward + c × √(ln(total_interactions) / action_count)
            └─────────┘     └──────────────────────────────────────┘
           Exploitation              Exploration
```

- **c = 2.0** (exploration parameter): Controls exploration vs exploitation trade-off
- **mean_reward**: Average success rate for this action (0.0 to 1.0)
- **action_count**: Number of times this action has been used
- **Agent always selects** the action with highest UCB score

### 10 Coaching Actions

| Action | Icon | Purpose | Example Use Case |
|--------|------|---------|------------------|
| `send_reminder` | 🔔 | Gentle nudge | User hasn't checked in recently |
| `send_tip` | 💡 | Practical advice | User asks "how can I improve?" |
| `send_quote` | ✨ | Inspiration | User feeling discouraged |
| `send_celebration` | 🎉 | Recognize success | User reaches milestone/streak |
| `send_reflection_question` | 🤔 | Deepen awareness | User wants to reflect |
| `reduce_load` | ⚖️ | Lower expectations | User struggling consistently |
| `switch_to_easy_variant` | 🔄 | Suggest alternative | User can't complete full habit |
| `stay_silent` | 🤫 | Minimal intervention | User doing well independently |
| `show_dashboard_notification` | 📊 | Redirect to insights | User asks about progress |
| `schedule_future_reminder` | ⏰ | Future check-in | User mentions future plans |

### Context Discretization

To handle infinite context space, continuous features are discretized:

**Streak Bins:**
- `0`: No current streak
- `1-3`: Just starting
- `4-7`: Building momentum  
- `8-30`: Established habit
- `30+`: Mastery level

**Context Key Format:**
```
{habit_name}|{sentiment}|{intent}|{time_of_day}|{streak_bin}
```

Example: `Morning Run|frustrated|seek_help|morning|1-3`

### Delayed Reward System

Rewards are computed when users log progress:

```python
# Binary reward (current implementation)
reward = 1.0 if completed else 0.0

# Can be extended to:
if completed:
    if sentiment == "positive": reward = 1.0
    elif sentiment == "neutral": reward = 0.7
    else: reward = 0.5  # negative but completed
else:
    reward = 0.0
```

Rewards are backpropagated to the most recent interaction, updating:
- Action-specific statistics (mean reward, count)
- Overall agent performance metrics
- UCB scores for future action selection

---

## 🎨 Frontend Design

### Theme & Styling

- **Color Scheme**: Professional blue theme
- **Dark Mode**: Full support with automatic switching
- **Component Library**: [shadcn/ui](https://ui.shadcn.com/) - Beautiful, accessible components
- **Icons**: [Lucide React](https://lucide.dev/) - Consistent, modern iconography
- **Responsive**: Mobile-first design with breakpoints at 768px, 1024px

### Action Badges

Each AI action is displayed with a distinctive color-coded badge:

| Action | Color | Badge Style |
|--------|-------|-------------|
| Reminder | Blue | `bg-blue-500` |
| Tip | Purple | `bg-purple-500` |
| Quote | Pink | `bg-pink-500` |
| Celebration | Green | `bg-green-500` |
| Reflection | Yellow | `bg-yellow-500` |
| Reduce Load | Orange | `bg-orange-500` |
| Easy Variant | Indigo | `bg-indigo-500` |
| Silent | Gray | `bg-gray-500` |
| Dashboard | Teal | `bg-teal-500` |
| Future Reminder | Cyan | `bg-cyan-500` |

---

## 🔧 Configuration

### Environment Variables

#### Backend (`api/.env`)

```env
# Database
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=habit_agent

# Security
JWT_SECRET_KEY=your_super_secret_key_minimum_32_characters
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI Service
GEMINI_API_KEY=your_gemini_api_key_from_google_ai_studio

# CORS
FRONTEND_URL=http://localhost:5173

# Optional
LOG_LEVEL=INFO
```

#### Frontend (`web/.env`)

```env
VITE_API_BASE_URL=http://localhost:8080/api/v1
```

### Getting API Keys

**Gemini API Key:**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with Google account
3. Create new API key
4. Copy to `GEMINI_API_KEY` in backend `.env`

---

## 🐛 Troubleshooting

### Common Issues

| Problem | Solution |
|---------|----------|
| **Chat not responding** | • Check backend logs for errors<br>• Verify `GEMINI_API_KEY` is set correctly<br>• Ensure MongoDB is running<br>• Check browser console for network errors |
| **RL always same action** | • Need more interactions (minimum ~10-20)<br>• Check rewards are being computed (view interaction history)<br>• May need to adjust exploration parameter in `rl_agent.py` |
| **Frontend type errors** | • Run `pnpm build` to see all type errors<br>• Ensure `web/src/types/` match backend schemas<br>• Check for missing imports |
| **Auth issues** | • Clear browser cookies<br>• Check JWT_SECRET_KEY is set<br>• Verify CORS settings allow credentials<br>• Check token expiration settings |
| **MongoDB connection** | • Ensure MongoDB is running: `mongod`<br>• Verify MONGO_URI in .env<br>• Check MongoDB logs for errors |

### Debug Mode

Enable detailed logging:

```bash
# Backend
LOG_LEVEL=DEBUG uvicorn app.main:app --reload

# Check logs
tail -f api/logs/app.log
```

### Testing Endpoints

```bash
# Health check
curl http://localhost:8080/health

# Test auth (after login)
curl http://localhost:8080/api/v1/auth/me \
  -H "Cookie: access_token=YOUR_TOKEN"

# View API docs
open http://localhost:8080/docs
```

---

## 🧪 Development

### Code Quality

```bash
# Backend - Run tests
cd api
pytest

# Backend - Type checking
mypy app/

# Backend - Linting
ruff check app/

# Frontend - Build check
cd web
pnpm build

# Frontend - Linting
pnpm lint

# Frontend - Type checking
pnpm type-check
```

### Adding New RL Actions

1. **Add action to backend** (`api/app/services/rl_agent.py`):
   ```python
   ALL_ACTIONS = [
       # ... existing actions
       "your_new_action"
   ]
   ```

2. **Update type** (`api/app/models/interactions.py`):
   ```python
   RLAction = Literal[
       # ... existing actions
       "your_new_action"
   ]
   ```

3. **Implement handler** (`api/app/services/action_handler.py`):
   ```python
   async def execute_your_new_action(context: RLContext) -> str:
       # Use Gemini to generate message
       prompt = f"Generate message for {context.habit_name}..."
       return await call_gemini(prompt)
   ```

4. **Update frontend type** (`web/src/types/rl.ts`):
   ```typescript
   export type RLAction = 
     // ... existing actions
     | 'your_new_action';
   ```

5. **Add badge styling** (`web/src/pages/Chat.tsx`):
   ```typescript
   const actionColors = {
     // ... existing colors
     your_new_action: 'bg-violet-500'
   };
   ```

### Database Migrations

Currently using MongoDB with Beanie ODM. Schema changes are applied automatically on server start. For production:

1. **Backup database** before changes:
   ```bash
   mongodump --uri="mongodb://localhost:27017/habit_agent" --out=backup/
   ```

2. **Test migrations** in development first

3. **Create migration script** if needed for complex changes

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

### Development Workflow

1. **Fork the repository**
   ```bash
   git clone https://github.com/Moniya03/habit-agent.git
   cd habit-agent
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow existing code structure: `controllers → services → models → schemas`
   - Keep TypeScript types synced with Pydantic schemas
   - Add comments for complex logic
   - Write tests for new features

4. **Test thoroughly**
   ```bash
   # Backend tests
   cd api && pytest
   
   # Frontend build
   cd web && pnpm build
   ```

5. **Commit with clear messages**
   ```bash
   git commit -m "feat: add new RL action for habit suggestions"
   ```

6. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

### Coding Standards

#### Python (Backend)
- Follow PEP 8 style guide
- Use type hints for all functions
- Document functions with docstrings
- Keep services focused (single responsibility)
- Use dependency injection pattern

#### TypeScript (Frontend)
- Use functional components with hooks
- Follow React best practices
- Use explicit types (avoid `any`)
- Keep components small and focused
- Use Tailwind for styling (no inline styles)

#### Git Commits
Follow [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting)
- `refactor:` Code refactoring
- `test:` Adding tests
- `chore:` Maintenance tasks

---

## 📚 Resources

### Documentation
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [React](https://react.dev/) - UI library
- [Beanie ODM](https://beanie-odm.dev/) - MongoDB async ODM
- [LangGraph](https://langchain-ai.github.io/langgraph/) - LLM orchestration
- [shadcn/ui](https://ui.shadcn.com/) - Component library

### Research Papers
- [UCB1 Algorithm](https://homes.di.unimi.it/~cesabian/Pubblicazioni/ml-02.pdf) - Auer et al., 2002
- [Contextual Bandits](https://arxiv.org/abs/1003.0146) - Langford & Zhang, 2007
- [Reinforcement Learning in Healthcare](https://www.nature.com/articles/s41746-019-0148-3)

### Related Projects
- [Habitica](https://habitica.com/) - Gamified habit tracking
- [Atomic Habits](https://jamesclear.com/atomic-habits) - Book on habit formation
- [Gym Retro](https://github.com/openai/retro) - RL environments

---

## 🗺️ Roadmap

### v1.0 (Current)
- ✅ User authentication and authorization
- ✅ Habit CRUD operations
- ✅ Progress logging with streaks
- ✅ UCB1 RL agent with 10 actions
- ✅ LangGraph context parsing
- ✅ Gemini LLM integration
- ✅ RL analytics and insights

### v1.1 (Next Release)
- [ ] User feedback buttons (👍👎) in chat
- [ ] RL confidence scores display
- [ ] Export/import habit data
- [ ] Email/push notifications
- [ ] Mobile responsive improvements

### v2.0 (Future)
- [ ] Multi-language support (i18n)
- [ ] Social features (share progress, challenges)
- [ ] Advanced visualizations (charts, heatmaps)
- [ ] Habit templates and recommendations
- [ ] Integration with fitness trackers
- [ ] Custom reward functions per user
- [ ] A/B testing framework for RL parameters
- [ ] Voice input for chat
- [ ] Habit reminder scheduling

### Research Ideas
- [ ] Deep RL (policy gradient methods)
- [ ] Multi-armed contextual Thompson Sampling
- [ ] Transfer learning across users
- [ ] Personalized exploration parameters
- [ ] Causal inference for intervention effectiveness

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2025 Moniya03

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

- **Google Gemini** for powerful LLM capabilities
- **LangChain team** for LangGraph framework
- **shadcn** for beautiful UI components
- **FastAPI community** for excellent documentation
- **Research community** for RL algorithms and insights

---

## 📞 Contact & Support

- **GitHub Issues**: [Report bugs or request features](https://github.com/Moniya03/habit-agent/issues)
- **Discussions**: [Ask questions or share ideas](https://github.com/Moniya03/habit-agent/discussions)
- **Email**: moniya03@example.com *(update with real email)*

---

<div align="center">

**Built with ❤️ by [Moniya03](https://github.com/Moniya03)**

⭐ Star this repo if you find it helpful!

[Report Bug](https://github.com/Moniya03/habit-agent/issues) • [Request Feature](https://github.com/Moniya03/habit-agent/issues) • [View Demo](#) *(coming soon)*

</div>

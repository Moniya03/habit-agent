# Reinforcement Learning System for Habit Tracking

## 📚 Overview

This system implements a **UCB1 Contextual Bandit** reinforcement learning agent integrated with a **LangGraph LLM pipeline** to provide personalized habit coaching interventions.

### Key Components

1. **LangGraph Pipeline**: Parses user messages into structured context
2. **UCB1 RL Agent**: Selects optimal actions using exploration-exploitation balance
3. **Delayed Reward System**: Computes rewards when users log progress
4. **Action Handlers**: Execute selected actions and generate responses

---

## 🏗️ Architecture

```
User Message → LangGraph → RLContext → RL Agent → Action → Response
                    ↓                       ↓           ↓
                 Database              Interaction   Generated
                (streak)               (reward=0)    Message
                                            ↓
                                    Progress Log
                                            ↓
                                    Compute Reward
                                            ↓
                                    Update Agent + DB
```

---

## 🔄 Complete Workflow

### 1. User Chats

**Endpoint**: `POST /api/v1/chat`

```json
{
  "message": "I'm struggling with my morning run",
  "user_id": "507f1f77bcf86cd799439011",
  "habit_id": "507f1f77bcf86cd799439012"
}
```

**Response**:
```json
{
  "success": true,
  "message": "Message parsed successfully",
  "data": {
    "parsed_context": {
      "habit_name": "Morning Run",
      "sentiment": "frustrated",
      "intent": "seek_help",
      "time_of_day": "morning",
      "streak": 3
    }
  }
}
```

### 2. Get Recommendation

**Endpoint**: `POST /api/v1/chat/recommend`

```json
{
  "user_id": "507f1f77bcf86cd799439011",
  "habit_id": "507f1f77bcf86cd799439012",
  "context": {
    "habit_name": "Morning Run",
    "sentiment": "frustrated",
    "intent": "seek_help",
    "time_of_day": "morning",
    "streak": 3
  }
}
```

**Response**:
```json
{
  "success": true,
  "message": "Recommendation generated successfully",
  "data": {
    "action": "send_tip",
    "message": "💡 Try setting out your running clothes the night before. This removes one barrier and makes it easier to start your morning run!",
    "interaction_id": "507f1f77bcf86cd799439013"
  }
}
```

### 3. User Logs Progress

**Endpoint**: `POST /api/v1/progress`

```json
{
  "habit_id": "507f1f77bcf86cd799439012",
  "completed": true,
  "log_date": "2025-11-13",
  "sentiment": "positive",
  "notes": "Felt great!"
}
```

**What Happens**:
1. Progress log is saved
2. System finds the most recent `Interaction` (from step 2)
3. Computes reward: `completed=true → reward=1.0`
4. Updates `Interaction.reward` in database
5. Updates RL agent's in-memory statistics
6. Persists aggregated stats to `RLStats` collection

---

## 🎯 Actions

The RL agent can select from 10 actions:

| Action | Description | Example |
|--------|-------------|---------|
| `send_reminder` | Friendly reminder | "Hey! Just a gentle reminder about your 'Morning Run' habit. You've got this! 💪" |
| `send_tip` | Practical advice | "💡 Try breaking your run into smaller intervals. Start with just 5 minutes!" |
| `send_quote` | Motivational quote | "✨ 'Success is the sum of small efforts repeated day in and day out.'" |
| `send_celebration` | Celebrate progress | "🎉 Amazing! You're on a 7-day streak with 'Morning Run'! Keep going!" |
| `send_reflection_question` | Reflective prompt | "🤔 What's one thing that would make 'Morning Run' easier for you tomorrow?" |
| `reduce_load` | Suggest lower goal | "How about we reduce your goal from 5km to 2km temporarily?" |
| `switch_to_easy_variant` | Easier version | "💭 What if you try a simple 10-minute walk today instead?" |
| `stay_silent` | Minimal intervention | "I'm here when you need me. You've got this! 👍" |
| `show_dashboard_notification` | Dashboard alert | "Check your dashboard for insights about 'Morning Run'. Your 3-day streak is looking great! 📊" |
| `schedule_future_reminder` | Future check-in | "I'll check in with you about 'Morning Run' tomorrow morning. Keep up the great work! ⏰" |

---

## 🧠 UCB1 Algorithm

The agent uses **Upper Confidence Bound (UCB1)** to balance exploration vs exploitation:

```
UCB1 Score = mean_reward + exploration_param * sqrt(ln(total_count) / action_count)
              ↑                                   ↑
         Exploitation                       Exploration
```

- **High mean_reward**: Action has worked well in the past
- **Low action_count**: Action hasn't been tried much → explore it
- **exploration_param=2.0**: Controls how much to explore

The agent always picks the action with the **highest UCB1 score**.

---

## 📊 Context Discretization

To handle infinite context space, we discretize continuous features:

### Streak Bins
- `0`: No streak
- `1-3`: Starting out
- `4-7`: Building momentum
- `8-30`: Established habit
- `30+`: Master level

### Context Key Format
```
{habit_name}|{sentiment}|{intent}|{time_of_day}|{streak_bin}
```

Example:
```
Morning Run|frustrated|seek_help|morning|1-3
```

---

## 🗄️ Data Models

### Interaction
```python
{
  "user": ObjectId("..."),
  "habit": ObjectId("..."),
  "context": {
    "habit_name": "Morning Run",
    "sentiment": "frustrated",
    "intent": "seek_help",
    "time_of_day": "morning",
    "streak": 3
  },
  "action": "send_tip",
  "reward": 0.0,  # Updated later
  "timestamp": "2025-11-13T08:30:00Z"
}
```

### RLStats (Aggregated)
```python
{
  "user": ObjectId("..."),
  "habit": ObjectId("..."),
  "total_interactions": 42,
  "average_reward": 0.71,
  "best_action": "send_tip",
  "action_stats": {
    "send_tip": {
      "mean_reward": 0.85,
      "count": 12
    },
    "send_reminder": {
      "mean_reward": 0.60,
      "count": 8
    }
    // ... more actions
  },
  "updated_at": "2025-11-13T10:00:00Z"
}
```

---

## 🔌 API Endpoints

### Chat & Recommendations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/chat` | Parse user message into RLContext |
| POST | `/api/v1/chat/recommend` | Get action recommendation |

### RL Statistics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/rl/stats/{habit_id}` | Get RL statistics for a habit |
| GET | `/api/v1/rl/interactions/{habit_id}` | Get interaction history |
| POST | `/api/v1/rl/feedback` | Manual feedback (testing/corrections) |

### Progress (Extended)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/progress` | Log progress + compute reward |

---

## 🚀 Setup & Configuration

### 1. Install Dependencies

```bash
cd api
pip install -e .
```

### 2. Set Environment Variables

Create `.env` file:

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=habit_agent
GEMINI_API_KEY=your_gemini_api_key_here
JWT_SECRET_KEY=your_secret_key
```

### 3. Run the Server

```bash
uvicorn app.main:app --reload
```

---

## 🧪 Testing the System

### Step 1: Create a Habit
```bash
POST /api/v1/habits
{
  "name": "Morning Run",
  "description": "Run 5km every morning",
  "frequency": "daily"
}
```

### Step 2: Chat with AI
```bash
POST /api/v1/chat
{
  "message": "I'm feeling tired today",
  "user_id": "...",
  "habit_id": "..."
}
```

### Step 3: Get Recommendation
```bash
POST /api/v1/chat/recommend
{
  "user_id": "...",
  "habit_id": "...",
  "context": { ... from chat response ... }
}
```

### Step 4: Log Progress
```bash
POST /api/v1/progress
{
  "habit_id": "...",
  "completed": true,
  "log_date": "2025-11-13"
}
```

### Step 5: Check Stats
```bash
GET /api/v1/rl/stats/{habit_id}
```

---

## 📈 Monitoring & Analytics

### View RL Statistics

```bash
GET /api/v1/rl/stats/{habit_id}
```

**Response**:
```json
{
  "habit_id": "...",
  "total_interactions": 25,
  "average_reward": 0.68,
  "best_action": "send_celebration",
  "action_stats": {
    "send_celebration": {
      "mean_reward": 0.92,
      "count": 6,
      "ucb_score": 1.15
    },
    "send_tip": {
      "mean_reward": 0.71,
      "count": 8,
      "ucb_score": 0.94
    }
    // ...
  }
}
```

### View Interaction History

```bash
GET /api/v1/rl/interactions/{habit_id}?limit=20
```

---

## 🔧 Advanced Configuration

### Adjust Exploration Parameter

In `app/services/rl_agent.py`:

```python
agent = UCB1Agent(exploration_param=2.0)  # Default
# Higher value → more exploration
# Lower value → more exploitation
```

### Customize Reward Function

In `app/services/reward_service.py`:

```python
# Current: binary reward (0 or 1)
reward = 1.0 if completed else 0.0

# Alternative: continuous reward based on sentiment
if completed:
    if progress_log.sentiment == "positive":
        reward = 1.0
    elif progress_log.sentiment == "neutral":
        reward = 0.7
    else:  # negative but still completed
        reward = 0.5
else:
    reward = 0.0
```

---

## 🐛 Debugging

### Enable Debug Logging

In `.env`:
```env
LOG_LEVEL=DEBUG
```

### Check Agent Memory

```python
from app.services.rl_agent import get_rl_agent

agent = get_rl_agent()
print(agent.stats)  # View in-memory statistics
print(agent.context_counts)  # View context frequencies
```

### Manual Feedback

```bash
POST /api/v1/rl/feedback
{
  "interaction_id": "...",
  "reward": 0.8
}
```

---

## 🎓 Key Concepts

### Delayed Reward
- Reward is not known when action is taken
- Computed later when user logs progress
- Realistic for behavior change scenarios

### Exploration vs Exploitation
- **Exploration**: Try new actions to learn
- **Exploitation**: Use best known actions
- UCB1 automatically balances both

### Contextual Bandit
- Different contexts require different actions
- Agent learns context → action mappings
- More sophisticated than standard multi-armed bandit

---

## 📚 Further Reading

- [UCB1 Algorithm](https://www.cs.mcgill.ca/~vkules/bandits.pdf)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Contextual Bandits](https://arxiv.org/abs/1003.0146)

---

## 🤝 Contributing

When adding new actions:

1. Add action name to `ALL_ACTIONS` in `services/rl_agent.py`
2. Add to `RLAction` type in `models/interactions.py`
3. Implement handler in `services/action_handler.py`
4. Test with various contexts

---

## 📝 License

MIT License - See LICENSE file for details

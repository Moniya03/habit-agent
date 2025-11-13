# 🚀 Quick Start Guide - RL Habit Agent

## Installation & Setup

### 1. Install Dependencies

```bash
cd api
pip install -e .
```

This will install:
- FastAPI, Beanie, Motor (existing)
- LangChain, LangGraph, langchain-google-genai (new)

### 2. Set Environment Variables

Create `api/.env`:

```env
# MongoDB
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=habit_agent

# Gemini API Key (Required for LangGraph)
GEMINI_API_KEY=your_gemini_api_key_here

# JWT (existing)
JWT_SECRET_KEY=your_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS (existing)
FRONTEND_URL=http://localhost:5173
```

**Get Gemini API Key**: https://aistudio.google.com/app/apikey

### 3. Start MongoDB

```bash
# If using Docker
docker run -d -p 27017:27017 --name mongodb mongo

# Or use your existing MongoDB instance
```

### 4. Run the Server

```bash
cd api
uvicorn app.main:app --reload
```

Server starts at: http://localhost:8000

API Docs: http://localhost:8000/docs

---

## 🧪 Testing the RL System

### Step 1: Create a User (if not exists)

```bash
POST http://localhost:8000/api/v1/auth/signup
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "password123",
  "name": "Test User"
}
```

Save the `access_token` from the response.

### Step 2: Create a Habit

```bash
POST http://localhost:8000/api/v1/habits
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "name": "Morning Run",
  "description": "Run 5km every morning",
  "frequency": "daily",
  "goal": 5
}
```

Save the `id` from the response (this is your `habit_id`).

### Step 3: Chat with AI (Parse Message)

```bash
POST http://localhost:8000/api/v1/chat
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "message": "I'm feeling really tired today and don't want to run",
  "user_id": "YOUR_USER_ID",
  "habit_id": "YOUR_HABIT_ID"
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
      "sentiment": "negative",
      "intent": "seek_help",
      "time_of_day": "morning",
      "streak": 0
    }
  }
}
```

### Step 4: Get Recommendation

```bash
POST http://localhost:8000/api/v1/chat/recommend
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "user_id": "YOUR_USER_ID",
  "habit_id": "YOUR_HABIT_ID",
  "context": {
    "habit_name": "Morning Run",
    "sentiment": "negative",
    "intent": "seek_help",
    "time_of_day": "morning",
    "streak": 0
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
    "message": "💡 Try starting with just 5 minutes of walking. Small steps build momentum!",
    "interaction_id": "673ab123..."
  }
}
```

The system has now:
- Selected an action using RL (e.g., `send_tip`)
- Generated a personalized message
- Created an `Interaction` record with `reward=0`

### Step 5: Log Progress

```bash
POST http://localhost:8000/api/v1/progress
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "habit_id": "YOUR_HABIT_ID",
  "completed": true,
  "log_date": "2025-11-13",
  "sentiment": "positive",
  "notes": "Did 10 minutes of walking!"
}
```

**What Happens**:
1. Progress log is saved ✅
2. System finds the Interaction from Step 4
3. Computes reward: `completed=true → reward=1.0`
4. Updates the Interaction document
5. Updates RL agent's in-memory statistics
6. Saves aggregated stats to RLStats collection

The RL agent has now learned that `send_tip` worked for this context!

### Step 6: Check RL Statistics

```bash
GET http://localhost:8000/api/v1/rl/stats/YOUR_HABIT_ID
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Response**:
```json
{
  "success": true,
  "data": {
    "habit_id": "...",
    "total_interactions": 1,
    "average_reward": 1.0,
    "best_action": "send_tip",
    "action_stats": {
      "send_tip": {
        "mean_reward": 1.0,
        "count": 1,
        "ucb_score": 999.0
      },
      "send_reminder": {
        "mean_reward": 0.0,
        "count": 0,
        "ucb_score": 999.0
      }
      // ...
    }
  }
}
```

### Step 7: See Interaction History

```bash
GET http://localhost:8000/api/v1/rl/interactions/YOUR_HABIT_ID?limit=10
Authorization: Bearer YOUR_ACCESS_TOKEN
```

---

## 🔄 Complete Cycle

```
1. User chats → LangGraph parses → Get context
2. System recommends → RL agent selects action → Generate message
3. User completes habit → Log progress → Compute reward
4. RL agent learns → Next time, better recommendations!
```

---

## 📊 Example Full Flow

### Scenario: User struggles with running habit

**Day 1**:
```
User: "I'm too tired to run today"
→ Context: {sentiment: "negative", intent: "seek_help", streak: 0}
→ RL Action: send_tip (randomly selected, no data yet)
→ Message: "💡 Try just 5 minutes of walking"
→ User completes: true
→ Reward: 1.0
→ Agent learns: send_tip works for negative sentiment!
```

**Day 2**:
```
User: "Not feeling motivated"
→ Context: {sentiment: "negative", intent: "seek_help", streak: 1}
→ RL Action: send_tip (selected because it worked before)
→ Message: "💡 Break it into 1-minute intervals"
→ User completes: true
→ Reward: 1.0
→ Agent reinforces: send_tip is great for negative sentiment!
```

**Day 3**:
```
User: "I did it!"
→ Context: {sentiment: "positive", intent: "celebrate", streak: 2}
→ RL Action: send_celebration (tries something new)
→ Message: "🎉 Amazing! You're on a 2-day streak!"
→ User completes: true
→ Reward: 1.0
→ Agent learns: send_celebration works for positive sentiment!
```

Over time, the agent learns:
- Negative sentiment → send_tip or reduce_load
- Positive sentiment → send_celebration
- Long streak → stay_silent (user has momentum)
- Frustrated → switch_to_easy_variant

---

## 🐛 Troubleshooting

### "GEMINI_API_KEY not set"
Solution: Add your Gemini API key to `.env`

### "MongoDB connection failed"
Solution: Make sure MongoDB is running on port 27017

### "Import langchain_google_genai could not be resolved"
Solution: Run `pip install -e .` to install dependencies

### "No recent interaction found"
This is normal! It means no recommendation was made in the last 24 hours.
The system will continue working normally.

---

## 🎯 Next Steps

1. **Test with multiple habits**: Each habit has independent RL learning
2. **Try different scenarios**: Experiment with various user messages
3. **Monitor statistics**: Watch how the agent learns over time
4. **Adjust exploration**: Tune `exploration_param` in `rl_agent.py`
5. **Customize actions**: Add new action handlers in `action_handler.py`

---

## 📚 Documentation

- **Full System Docs**: See `RL_SYSTEM_README.md`
- **Implementation Details**: See `IMPLEMENTATION_COMPLETE.md`
- **API Docs**: http://localhost:8000/docs

---

## 🎉 You're Ready!

The RL system is fully implemented and ready to use. Start testing and watch it learn from user interactions!

**Key Insight**: The more users interact with the system, the better it gets at providing personalized recommendations. Each habit builds its own learned model.

# Frontend RL Integration Guide

## Overview
The frontend has been integrated with the RL-powered backend for personalized habit coaching.

## Changes Made

### 1. Type Definitions (`src/types/rl.ts`)
Created comprehensive TypeScript types for the RL system:

```typescript
- RLContext: User context for RL decisions
- RLChatRequest/RLChatResponse: Chat endpoint types
- RLRecommendRequest/RLRecommendResponse: Recommendation types
- RLStats: RL agent statistics
- Interaction: Interaction history
- RLAction: Union type of all 10 possible actions
```

**Note:** Types were renamed with "RL" prefix to avoid conflicts with existing `ChatRequest`/`ChatResponse` in `user.ts`.

### 2. RL Service (`src/services/api/rlService.ts`)
Created API service with the following methods:

- `parseMessage(message, userId, habitId)` - Parse user message into RL context
- `getRecommendation(context, userId, habitId)` - Get RL-powered action recommendation
- `getStats(userId, habitId?)` - Get RL agent statistics
- `getInteractions(userId, habitId?, limit?)` - Get interaction history
- `provideFeedback(interactionId, rating, userId)` - Provide feedback for delayed reward
- `chatWithCoach(message, userId, habitId)` - **Combined flow**: Parse → Recommend in one call

### 3. Updated Chat Page (`src/pages/Chat.tsx`)

#### Key Features:
1. **Habit Selection**
   - Dropdown to select which habit to get coaching for
   - Disables chat until a habit is selected
   - Shows selected habit context banner

2. **RL-Powered Responses**
   - Uses `rlService.chatWithCoach()` for all messages
   - Displays action type badges with color coding:
     - 💡 Blue: Reminders
     - 💜 Purple: Tips
     - 💗 Pink: Quotes
     - 💚 Green: Celebrations
     - 💛 Yellow: Reflection Questions
     - 🧡 Orange: Reduce Load
     - 💙 Indigo: Easy Variant
     - ⚫ Gray: Stay Silent
     - 🩵 Teal: Dashboard Notification
     - 💙 Cyan: Future Reminder

3. **Enhanced UI**
   - Action badges show which RL action was chosen
   - Quick question suggestions contextual to habits
   - Info banner explaining RL learning

4. **Authentication**
   - Uses authenticated user from `authStore`
   - No more mock user IDs

## Backend Configuration

### Environment Variables (.env)
Make sure your `.env` file has:

```env
GEMINI_API_KEY=your_actual_api_key_here
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=habit_coach
JWT_SECRET=your_secret_key
```

### Key Backend Changes:
- ✅ `config.py`: Added `GEMINI_API_KEY` to Settings class
- ✅ `langraph_service.py`: Uses `settings.GEMINI_API_KEY` instead of `os.getenv()`
- ✅ `action_handler.py`: Uses `settings.GEMINI_API_KEY` instead of `os.getenv()`

## Testing the Integration

### 1. Start Backend
```bash
cd api
uvicorn app.main:app --reload
```

### 2. Start Frontend
```bash
cd web
pnpm dev
```

### 3. Test Flow
1. Login/Signup
2. Create a habit if you don't have one
3. Go to Chat page
4. Select a habit from dropdown
5. Send a message like "I'm feeling unmotivated"
6. Watch the RL agent select an action and respond
7. Notice the action badge (e.g., "💡 tip", "🎉 celebration")

## RL Actions Explained

| Action | When Used | Purpose |
|--------|-----------|---------|
| `send_reminder` | User has forgotten/needs push | Gentle reminder to complete habit |
| `send_tip` | User needs guidance | Educational tips about the habit |
| `send_quote` | User needs inspiration | Motivational quotes |
| `send_celebration` | User doing well | Celebrate progress/wins |
| `send_reflection_question` | Deep engagement needed | Thought-provoking questions |
| `reduce_load` | User struggling with difficulty | Suggest reducing habit load |
| `switch_to_easy_variant` | User finding it too hard | Suggest easier version |
| `stay_silent` | User doing fine | No intervention needed |
| `show_dashboard_notification` | Passive reminder | Non-intrusive dashboard alert |
| `schedule_future_reminder` | Proactive scheduling | Plan future check-ins |

## How UCB1 RL Works

1. **Context Extraction**: User message → RLContext (intent, sentiment, streak, etc.)
2. **Action Selection**: UCB1 algorithm picks best action based on:
   - Historical success rate (exploitation)
   - Uncertainty/exploration bonus (exploration)
3. **Execution**: Action handler generates personalized message via Gemini LLM
4. **Learning**: User feedback (explicit or implicit) updates action statistics

## Type Safety

All API calls are fully typed:
- Request payloads match backend Pydantic schemas
- Response types match backend response models
- TypeScript will catch any mismatches at compile time

## Troubleshooting

### Issue: "GEMINI_API_KEY not found"
**Solution**: Make sure `.env` file has `GEMINI_API_KEY=your_key`

### Issue: "Select a habit first..."
**Solution**: You need at least one active habit. Go to Habits page and create one.

### Issue: Types don't match
**Solution**: Backend schemas were changed. Frontend types in `rl.ts` match current backend.

### Issue: No response from chat
**Solution**:
1. Check backend logs for errors
2. Verify Gemini API key is valid
3. Check MongoDB connection
4. Look for errors in browser console

## Future Enhancements

Possible improvements:
- [ ] Show RL confidence scores in UI
- [ ] Add feedback buttons (👍👎) for explicit rewards
- [ ] Display RL stats dashboard
- [ ] Show which actions work best for each user
- [ ] Add action history timeline
- [ ] Real-time RL learning visualization

## Related Files

**Frontend:**
- `web/src/types/rl.ts` - Type definitions
- `web/src/services/api/rlService.ts` - API service
- `web/src/pages/Chat.tsx` - Chat UI with RL integration

**Backend:**
- `api/app/services/langraph_service.py` - LangGraph pipeline
- `api/app/services/rl_agent.py` - UCB1 agent
- `api/app/services/action_handler.py` - Action execution
- `api/app/services/reward_service.py` - Delayed rewards
- `api/app/controllers/chat_controller.py` - Chat endpoints

## Documentation

See also:
- `api/IMPLEMENTATION_SUMMARY.md` - Backend RL system overview
- `web/IMPLEMENTATION_SUMMARY.md` - Frontend overview
- `AUTH_SETUP.md` - Authentication setup

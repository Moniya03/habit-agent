# 🚀 Quick Start Guide - HabitCoach AI Frontend

## Prerequisites
- Node.js 18+ installed
- pnpm installed (`npm install -g pnpm`)
- Backend API running on `http://localhost:8000`

## Step 1: Install Dependencies
```bash
cd web
pnpm install
```

## Step 2: Configure Environment
```bash
# The .env file is already created with:
# VITE_API_BASE_URL=http://localhost:8000
```

## Step 3: Start Development Server
```bash
pnpm dev
```

The app will open at **http://localhost:5173**

## Step 4: Start the Backend API
In a separate terminal:
```bash
cd ../api
# Follow the API README to start the FastAPI server
```

## 🎯 First-Time Usage

### 1. Dashboard (/)
- View at: http://localhost:5173/
- See overview of all habits
- Quick stats on streaks and completion rates
- Click "New Habit" to get started

### 2. Create Your First Habit (/habits)
- Click "+ New Habit" button
- Fill in:
  - **Name**: e.g., "Morning Exercise"
  - **Goal**: e.g., "Exercise 5 days a week"
  - **Time**: Select morning/afternoon/evening/anytime
  - **Category**: Select health/productivity/fitness/etc.
- Click "Create Habit"

### 3. Log Progress (/progress)
- Select a habit from dropdown
- Choose date (defaults to today)
- Select your sentiment (motivated/neutral/struggling/accomplished)
- Add optional notes
- Click "Completed" or "Skipped"

### 4. View Analytics (/analytics)
- See completion rates per habit
- Track streaks (current and longest)
- View RL insights (when available)
- Monitor overall performance

### 5. AI Coach (/chat)
- Chat with AI coach (placeholder responses for now)
- Ask questions about habits
- Get motivation
- Request progress reviews

## 🎨 UI Features

### Theme Toggle
- Click the sun/moon icon in the header
- Switches between light and dark mode
- Preference saved to localStorage

### Mobile Navigation
- On mobile: Click hamburger menu to open sidebar
- Overlay closes sidebar
- Responsive on all screen sizes

## 🔧 Troubleshooting

### API Connection Issues
If you see network errors:
1. Verify backend is running: `curl http://localhost:8000/docs`
2. Check `.env` file has correct `VITE_API_BASE_URL`
3. Check browser console for CORS errors

### Build Errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules
pnpm install

# Clear Vite cache
rm -rf node_modules/.vite
pnpm dev
```

### Type Errors
```bash
# Rebuild TypeScript
pnpm build

# Check for errors
pnpm exec tsc --noEmit
```

## 📝 Mock Data

The app currently uses a mock user ID: `507f1f77bcf86cd799439011`

This is hardcoded in:
- `src/pages/Dashboard.tsx`
- `src/pages/Habits.tsx`
- `src/pages/Progress.tsx`
- `src/pages/Chat.tsx`
- `src/pages/Analytics.tsx`

Replace with actual auth when implementing user login.

## 🎯 Testing the Flow

1. **Create a habit**: Go to /habits → Click "New Habit" → Fill form → Submit
2. **Log progress**: Go to /progress → Select habit → Choose sentiment → Click "Completed"
3. **View stats**: Go to /analytics → See your completion rate and streak
4. **Check dashboard**: Go to / → See updated stats and today's progress
5. **Chat with AI**: Go to /chat → Ask a question (gets placeholder response)

## 🚀 Next Steps

1. Start backend API server
2. Create 2-3 test habits
3. Log progress for a few days
4. Explore analytics and RL insights
5. Test theme switching
6. Try mobile responsive design

## 💡 Tips

- **Use consistent logging**: Log every day for accurate analytics
- **Add notes**: Helps track patterns and insights
- **Check streaks**: Build momentum with consecutive days
- **Explore all pages**: Each has unique features
- **Toggle theme**: See how the blue theme looks in both modes

## 🐛 Known Issues

- AI chat endpoints are placeholders (returns mock responses)
- Some analytics endpoints may not be implemented yet
- User authentication is not implemented (using mock user ID)

## 📚 Learn More

- See [README.md](./README.md) for full documentation
- See [INSTRUCTIONS.md](./INSTRUCTIONS.md) for style guide
- Check API documentation at http://localhost:8000/docs

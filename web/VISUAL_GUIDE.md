# 🎨 HabitCoach AI - Visual Structure Overview

## 🏠 Application Layout

```
┌─────────────────────────────────────────────────────────────┐
│ Header (Theme Toggle, User Profile)                        │
├───────────┬─────────────────────────────────────────────────┤
│           │                                                 │
│ Sidebar   │ Main Content Area                              │
│           │                                                 │
│ • Home    │ ┌─────────────────────────────────────────┐   │
│ • Habits  │ │                                         │   │
│ • Analytics│                                         │   │
│ • AI Coach│           Page Content                   │   │
│           │                                         │   │
│           │                                         │   │
│           │                                         │   │
│           │ └─────────────────────────────────────────┘   │
│           │                                                 │
└───────────┴─────────────────────────────────────────────────┘
```

## 📄 Page Structures

### 1. Dashboard (`/`)

```
┌──────────────────────────────────────────────────────────────┐
│ Dashboard                                                    │
│ Welcome back! Here's your habit overview                     │
│                                                              │
│ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│ │ Total   │ │ Active  │ │Completion│ │ Today's │          │
│ │ Habits  │ │ Streaks │ │  Rate    │ │Progress │          │
│ │   5     │ │   3 🔥  │ │   85%    │ │  3/5    │          │
│ └─────────┘ └─────────┘ └─────────┘ └─────────┘          │
│                                                              │
│ Today's Habits                                               │
│ ┌──────────────────────────────────────────────────────┐   │
│ │ ✓ Morning Exercise     [morning] [health]  Logged   │   │
│ │ ○ Read 30 mins        [evening] [learning] Log Now  │   │
│ │ ○ Meditation          [morning] [mindfulness] ...   │   │
│ └──────────────────────────────────────────────────────┘   │
│                                                              │
│ Quick Actions                                                │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐                    │
│ │ 🎯 Manage│ │ 📊 View  │ │ 💬 AI    │                    │
│ │  Habits  │ │ Analytics│ │  Coach   │                    │
│ └──────────┘ └──────────┘ └──────────┘                    │
└──────────────────────────────────────────────────────────────┘
```

### 2. Habits (`/habits`)

```
┌──────────────────────────────────────────────────────────────┐
│ Habits                               [+ New Habit] Button    │
│ Manage your daily habits and goals                           │
│                                                              │
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│ │🎯 Morning   │ │🎯 Reading   │ │🎯 Meditation│          │
│ │  Exercise   │ │  30 mins    │ │  Practice   │          │
│ │             │ │             │ │             │          │
│ │ Goal: 5x/wk │ │ Goal: Daily │ │ Goal: Calm  │          │
│ │             │ │             │ │             │          │
│ │ [morning]   │ │ [evening]   │ │ [morning]   │          │
│ │ [health]    │ │ [learning]  │ │[mindfulness]│          │
│ │ Active      │ │ Active      │ │ Active      │          │
│ │ ✏️  🗑️      │ │ ✏️  🗑️      │ │ ✏️  🗑️      │          │
│ └─────────────┘ └─────────────┘ └─────────────┘          │
└──────────────────────────────────────────────────────────────┘
```

### 3. Progress (`/progress`)

```
┌──────────────────────────────────────────────────────────────┐
│ Log Progress                                                 │
│ Track your daily habit completion                            │
│                                                              │
│ ┌─────────────────────────┐ ┌────────────────┐            │
│ │ Log Today's Progress    │ │ Tips for       │            │
│ │                         │ │ Success        │            │
│ │ Select Habit:           │ │                │            │
│ │ [Morning Exercise ▼]    │ │ 🎯 Be          │            │
│ │                         │ │    Consistent  │            │
│ │ ┌─────────────────────┐ │ │                │            │
│ │ │ Morning Exercise    │ │ │ 📝 Add Notes   │            │
│ │ │ Goal: 5x/week       │ │ │                │            │
│ │ │ [morning] [health]  │ │ │ 🔥 Build       │            │
│ │ └─────────────────────┘ │ │    Streaks     │            │
│ │                         │ │                │            │
│ │ Date: [2025-11-11]      │ │ 💪 Stay        │            │
│ │                         │ │    Positive    │            │
│ │ How did you feel?       │ │                │            │
│ │ [😊 Motivated]          │ └────────────────┘            │
│ │ [😐 Neutral]            │                                │
│ │ [😟 Struggling]         │                                │
│ │ [✅ Accomplished]       │                                │
│ │                         │                                │
│ │ Notes:                  │                                │
│ │ [Text area...]          │                                │
│ │                         │                                │
│ │ [✓ Completed] [Skip]    │                                │
│ └─────────────────────────┘                                │
└──────────────────────────────────────────────────────────────┘
```

### 4. Chat (`/chat`)

```
┌──────────────────────────────────────────────────────────────┐
│ AI Coach                                                     │
│ Get personalized motivation and guidance                     │
│                                                              │
│ ┌────────────────────────┐ ┌──────────────┐                │
│ │ Chat with AI Coach     │ │ Quick        │                │
│ │                        │ │ Questions    │                │
│ │ ┌────────────────────┐ │ │              │                │
│ │ │ 🤖 Hi! I'm your   │ │ │ [How can I   │                │
│ │ │    HabitCoach AI  │ │ │  stay        │                │
│ │ │    9:00 AM        │ │ │  motivated?] │                │
│ │ │                   │ │ │              │                │
│ │ │      How's your   👤│ │ [Tips for    │                │
│ │ │      progress?    │ │ │  building    │                │
│ │ │      9:01 AM      │ │ │  habits?]    │                │
│ │ │                   │ │ │              │                │
│ │ │ 🤖 Great! Keep   │ │ │ [Review my   │                │
│ │ │    going!         │ │ │  progress]   │                │
│ │ │    9:01 AM        │ │ │              │                │
│ │ └────────────────────┘ │ └──────────────┘                │
│ │                        │                                  │
│ │ [Type message...] [📤] │                                  │
│ └────────────────────────┘                                  │
│                                                              │
│ ℹ️ AI Coach (Beta) - Uses RL for personalization            │
└──────────────────────────────────────────────────────────────┘
```

### 5. Analytics (`/analytics`)

```
┌──────────────────────────────────────────────────────────────┐
│ Analytics                                                    │
│ Track your progress and insights                             │
│                                                              │
│ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│ │ Total   │ │Completion│ │ Longest │ │ Active  │          │
│ │ Logs    │ │  Rate    │ │ Streak  │ │ Streaks │          │
│ │  150    │ │   85%    │ │ 15 days │ │   3     │          │
│ └─────────┘ └─────────┘ └─────────┘ └─────────┘          │
│                                                              │
│ [Progress Overview] [RL Insights]                            │
│ ┌──────────────────┐ ┌──────────────────┐                  │
│ │🎯 Morning Exercise│ │🎯 Reading       │                  │
│ │  health           │ │  learning       │                  │
│ │                  │ │                  │                  │
│ │ Current: 7 🔥    │ │ Current: 3 🔥    │                  │
│ │ Longest: 15      │ │ Longest: 10      │                  │
│ │                  │ │                  │                  │
│ │ Completion: 85%  │ │ Completion: 70%  │                  │
│ │ ████████░░ 85%   │ │ ███████░░░ 70%   │                  │
│ │                  │ │                  │                  │
│ │ 25/30 completed  │ │ 21/30 completed  │                  │
│ └──────────────────┘ └──────────────────┘                  │
└──────────────────────────────────────────────────────────────┘
```

## 🎨 Color Scheme

### Light Mode
```
┌────────────────────────────────────┐
│ Background:  #FCFCFC (Near White) │
│ Cards:       #FFFFFF (White)      │
│ Primary:     #3B82F6 (Blue)       │
│ Text:        #0F172A (Dark)       │
│ Muted:       #64748B (Gray)       │
│ Border:      #E2E8F0 (Light Gray) │
└────────────────────────────────────┘
```

### Dark Mode
```
┌────────────────────────────────────┐
│ Background:  #0A0E1A (Dark Blue)  │
│ Cards:       #1A1F35 (Dark Gray)  │
│ Primary:     #60A5FA (Light Blue) │
│ Text:        #F8FAFC (Light)      │
│ Muted:       #94A3B8 (Gray)       │
│ Border:      #334155 (Dark Gray)  │
└────────────────────────────────────┘
```

## 📱 Responsive Breakpoints

```
Mobile:  < 768px   (1 column, hamburger menu)
Tablet:  768-1024px (2 columns, partial sidebar)
Desktop: > 1024px   (3-4 columns, full sidebar)
```

## 🎯 Component Patterns

### Card Pattern
```
┌───────────────────────────────┐
│ Icon  Title              Edit │
│ Description                   │
├───────────────────────────────┤
│                               │
│ Content Area                  │
│                               │
│ [Badge] [Badge]               │
│                               │
│ Metadata / Actions            │
└───────────────────────────────┘
```

### Form Pattern
```
┌───────────────────────────────┐
│ Dialog Title                  │
│ Description text              │
├───────────────────────────────┤
│                               │
│ Label                         │
│ [Input field...............]  │
│                               │
│ Label                         │
│ [Select dropdown.........▼]   │
│                               │
│         [Cancel] [Submit]     │
└───────────────────────────────┘
```

## 🎭 Icon Usage

```
🎯 Target    - Habits
📊 TrendingUp - Analytics
💬 MessageSquare - Chat
🏠 Home      - Dashboard
🔥 Flame     - Streaks
✅ Check     - Completed
❌ X         - Failed/Delete
✏️ Pencil    - Edit
📅 Calendar  - Date/Schedule
⚙️ Settings  - Configuration
🌙 Moon      - Dark mode
☀️ Sun       - Light mode
```

## 🎨 Design Principles

1. **Clean & Minimal** - White space, clear hierarchy
2. **Blue Accent** - Professional, trustworthy theme
3. **Card-based** - Contained, scannable content
4. **Icon-first** - Visual recognition before text
5. **Responsive** - Mobile-first approach
6. **Accessible** - High contrast, clear labels
7. **Consistent** - Same patterns everywhere

## 📐 Spacing System

```
xs:  4px   (0.25rem)
sm:  8px   (0.5rem)
md:  16px  (1rem)
lg:  24px  (1.5rem)
xl:  32px  (2rem)
2xl: 48px  (3rem)
```

## 🔤 Typography Scale

```
text-xs:   12px
text-sm:   14px
text-base: 16px
text-lg:   18px
text-xl:   20px
text-2xl:  24px
text-3xl:  30px
text-4xl:  36px
```

---

This visual guide helps maintain consistency across the entire application!

# HabitCoach AI - Frontend# React + TypeScript + Vite



A modern, intelligent habit-tracking dashboard built with React, TypeScript, and Tailwind CSS. Features AI-powered coaching using reinforcement learning to personalize motivation and insights.This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.



## 🎨 Tech StackCurrently, two official plugins are available:



- **Framework**: React 19 + TypeScript- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) (or [oxc](https://oxc.rs) when used in [rolldown-vite](https://vite.dev/guide/rolldown)) for Fast Refresh

- **Build Tool**: Vite- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh

- **Styling**: Tailwind CSS v4 + shadcn/ui components

- **Routing**: React Router v7## React Compiler

- **HTTP Client**: Axios

- **Icons**: Lucide ReactThe React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

- **Theme**: Blue-themed with light/dark mode support

## Expanding the ESLint configuration

## 🚀 Getting Started

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

### Prerequisites

```js

- Node.js 18+ export default defineConfig([

- pnpm (recommended) or npm  globalIgnores(['dist']),

  {

### Installation    files: ['**/*.{ts,tsx}'],

    extends: [

```bash      // Other configs...

# Install dependencies

pnpm install      // Remove tseslint.configs.recommended and replace with this

      tseslint.configs.recommendedTypeChecked,

# Set up environment variables      // Alternatively, use this for stricter rules

cp .env.example .env      tseslint.configs.strictTypeChecked,

      // Optionally, add this for stylistic rules

# Update .env with your API base URL if different      tseslint.configs.stylisticTypeChecked,

# VITE_API_BASE_URL=http://localhost:8000

```      // Other configs...

    ],

### Development    languageOptions: {

      parserOptions: {

```bash        project: ['./tsconfig.node.json', './tsconfig.app.json'],

# Start development server        tsconfigRootDir: import.meta.dirname,

pnpm dev      },

      // other options...

# The app will be available at http://localhost:5173    },

```  },

])

### Build```



```bashYou can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:

# Build for production

pnpm build```js

// eslint.config.js

# Preview production buildimport reactX from 'eslint-plugin-react-x'

pnpm previewimport reactDom from 'eslint-plugin-react-dom'

```

export default defineConfig([

## 📁 Project Structure  globalIgnores(['dist']),

  {

```    files: ['**/*.{ts,tsx}'],

src/    extends: [

├── components/      // Other configs...

│   ├── ui/              # shadcn/ui components      // Enable lint rules for React

│   └── layout/          # Layout components (Sidebar, Header, Layout)      reactX.configs['recommended-typescript'],

├── pages/               # Page components      // Enable lint rules for React DOM

│   ├── Dashboard.tsx    # Main dashboard with habit overview      reactDom.configs.recommended,

│   ├── Habits.tsx       # Habit CRUD management    ],

│   ├── Progress.tsx     # Daily progress logging    languageOptions: {

│   ├── Chat.tsx         # AI coach chat interface      parserOptions: {

│   └── Analytics.tsx    # Analytics and RL insights        project: ['./tsconfig.node.json', './tsconfig.app.json'],

├── services/        tsconfigRootDir: import.meta.dirname,

│   └── api/            # API service layer      },

│       ├── client.ts         # Axios configuration      // other options...

│       ├── habitService.ts   # Habit endpoints    },

│       ├── progressService.ts # Progress endpoints  },

│       ├── analyticsService.ts # Analytics endpoints])

│       └── chatService.ts    # AI chat endpoints (placeholder)```

├── types/              # TypeScript interfaces
│   ├── habit.ts
│   ├── progress.ts
│   ├── analytics.ts
│   └── user.ts
├── lib/                # Utilities
└── App.tsx             # Main app with routing
```

## 🎯 Features

### 1. Dashboard
- Quick overview of all habits
- Today's habit checklist
- Streak tracking
- Completion rate stats
- Quick action cards

### 2. Habit Management
- Create new habits with goals and categories
- Edit existing habits
- Delete habits with confirmation
- Time preference settings (morning/afternoon/evening/anytime)
- Category tagging (health, productivity, fitness, etc.)
- Active/inactive status

### 3. Progress Logging
- Daily check-ins for each habit
- Completion/skip tracking
- Sentiment selection (motivated, neutral, struggling, accomplished)
- Notes and reflections
- Date selection for past entries

### 4. AI Coach Chat
- Interactive chat interface with AI coach
- Personalized motivation messages
- Quick question suggestions
- Chat history (when backend is ready)
- Placeholder responses until AI endpoints are implemented

### 5. Analytics
- Overall completion rates
- Streak tracking and visualization
- Habit-wise progress breakdown
- RL insights and metrics
- Action performance tracking
- Best action recommendations

## 🎨 Design System

### Theme Colors (Blue)
The app uses a professional blue color scheme:
- **Light Mode**: Clean white backgrounds with blue accents
- **Dark Mode**: Deep dark backgrounds with bright blue highlights

### Component Library
Using shadcn/ui components:
- Card, Button, Input, Label
- Dialog, Tabs, Badge, Progress
- Select, Textarea, Dropdown Menu
- Avatar, Switch, Separator

### Icons
Lucide React icons for consistent, modern iconography

## 🔌 API Integration

### Backend Requirements
The frontend expects a FastAPI backend running on `http://localhost:8000` with the following endpoints:

#### Habits
- `POST /habit/create` - Create new habit
- `GET /habit/list/{user_id}` - Get all habits
- `GET /habit/{habit_id}` - Get habit details
- `PUT /habit/{habit_id}` - Update habit
- `DELETE /habit/{habit_id}` - Delete habit
- `GET /habit/active/{user_id}` - Get active habits

#### Progress
- `POST /progress/log` - Log daily progress
- `GET /progress/{habit_id}` - Get habit progress
- `GET /progress/recent/{user_id}` - Get recent logs

#### Analytics
- `GET /stats/{habit_id}` - Get RL statistics

#### AI Chat (Placeholder)
- `POST /ai/chat` - Send message to AI coach
- `GET /ai/chat/history/{user_id}` - Get chat history
- `GET /ai/motivation` - Get motivation message

### Mock User ID
Currently using a mock user ID: `507f1f77bcf86cd799439011`
Replace with actual authentication in production.

## 🎨 Style Guide

See [INSTRUCTIONS.md](./INSTRUCTIONS.md) for detailed:
- Import patterns
- Component usage guidelines
- Styling conventions
- shadcn/ui component installation
- Responsive design patterns
- Theme configuration

## 🧪 Adding New shadcn Components

```bash
# Install a specific component
pnpm dlx shadcn@latest add [component-name]

# Example
pnpm dlx shadcn@latest add calendar
```

## 🔧 Configuration

### Environment Variables
- `VITE_API_BASE_URL` - Backend API base URL (default: http://localhost:8000)
- `VITE_ENV` - Environment (development/production)

### Tailwind Configuration
Custom blue theme configured in `src/index.css` with CSS variables for both light and dark modes.

## 📱 Responsive Design

- **Mobile**: < 768px - Collapsible sidebar with overlay
- **Tablet**: 768px - 1024px - Adjusted layouts
- **Desktop**: > 1024px - Full sidebar navigation

## 🚧 Future Enhancements

- [ ] User authentication and registration
- [ ] Real AI chat integration
- [ ] Advanced charts and visualizations
- [ ] Habit reminders and notifications
- [ ] Social features (share progress, challenges)
- [ ] Export data functionality
- [ ] Habit templates and recommendations
- [ ] Multi-language support

## 🤝 Contributing

1. Follow the style guide in INSTRUCTIONS.md
2. Use TypeScript for type safety
3. Follow component patterns from shadcn/ui
4. Test across different screen sizes
5. Ensure dark mode compatibility

## 📄 License

Part of the HabitCoach AI project.

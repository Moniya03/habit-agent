# HabitCoach AI - Frontend Style Guide & Instructions

## 🎨 Design System

### Color Theme
- **Primary Theme**: Shadcn Blue (Professional, Trust, Productivity)
- **Dark Mode**: Deep blue accents with dark background
- **Light Mode**: Bright blue accents with white background

### Shadcn/UI Variables
Always use CSS variables from shadcn/ui instead of hardcoded colors:

```css
/* Use these variables */
background: hsl(var(--background));
foreground: hsl(var(--foreground));
primary: hsl(var(--primary));
primary-foreground: hsl(var(--primary-foreground));
secondary: hsl(var(--secondary));
muted: hsl(var(--muted));
accent: hsl(var(--accent));
destructive: hsl(var(--destructive));
border: hsl(var(--border));
```

## 📦 Component Import Pattern

### Shadcn Components
```typescript
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
```

### Icons
```typescript
import { Home, Target, TrendingUp, MessageSquare, Settings, Moon, Sun } from "lucide-react"
```

### API Services
```typescript
import { habitService } from "@/services/api/habitService"
import { progressService } from "@/services/api/progressService"
import { analyticsService } from "@/services/api/analyticsService"
```

### Types
```typescript
import type { Habit, HabitCreate, HabitUpdate } from "@/types/habit"
import type { ProgressLog, ProgressCreate } from "@/types/progress"
```

## 🏗️ Project Structure

```
src/
├── components/
│   ├── ui/              # Shadcn components
│   ├── layout/          # Layout components (Sidebar, Header, etc.)
│   └── features/        # Feature-specific components
├── pages/               # Page components
│   ├── Dashboard.tsx
│   ├── Habits.tsx
│   ├── Progress.tsx
│   ├── Chat.tsx
│   └── Analytics.tsx
├── services/
│   └── api/            # API service layer
├── types/              # TypeScript interfaces
├── lib/                # Utilities
└── hooks/              # Custom React hooks
```

## 🎯 UI Guidelines

### Layout
- **Sidebar**: Fixed left navigation (250px width)
- **Content**: Responsive with max-width container
- **Mobile**: Collapsible sidebar, bottom navigation optional

### Spacing
- Use Tailwind spacing: `p-4`, `p-6`, `space-y-4`, `gap-4`
- Card padding: `p-6`
- Section spacing: `space-y-6` or `space-y-8`

### Typography
```tsx
<h1 className="text-3xl font-bold">Page Title</h1>
<h2 className="text-2xl font-semibold">Section Title</h2>
<p className="text-muted-foreground">Description text</p>
```

### Cards
```tsx
<Card>
  <CardHeader>
    <CardTitle>Card Title</CardTitle>
    <CardDescription>Optional description</CardDescription>
  </CardHeader>
  <CardContent>
    {/* Content */}
  </CardContent>
</Card>
```

### Buttons
```tsx
<Button variant="default">Primary Action</Button>
<Button variant="outline">Secondary Action</Button>
<Button variant="ghost">Tertiary Action</Button>
<Button variant="destructive">Delete</Button>
```

### Forms
```tsx
<div className="space-y-2">
  <Label htmlFor="name">Field Label</Label>
  <Input id="name" placeholder="Enter value..." />
</div>
```

## 🔧 Installation Commands

### Install New Shadcn Components
```bash
pnpm dlx shadcn@latest add [component-name]
```

### Common Components
```bash
pnpm dlx shadcn@latest add button
pnpm dlx shadcn@latest add card
pnpm dlx shadcn@latest add input
pnpm dlx shadcn@latest add label
pnpm dlx shadcn@latest add dialog
pnpm dlx shadcn@latest add tabs
pnpm dlx shadcn@latest add badge
pnpm dlx shadcn@latest add progress
pnpm dlx shadcn@latest add select
pnpm dlx shadcn@latest add textarea
pnpm dlx shadcn@latest add dropdown-menu
pnpm dlx shadcn@latest add avatar
pnpm dlx shadcn@latest add calendar
pnpm dlx shadcn@latest add chart
pnpm dlx shadcn@latest add toast
pnpm dlx shadcn@latest add switch
pnpm dlx shadcn@latest add separator
```

## 🌙 Theme Toggle Implementation

```tsx
const [theme, setTheme] = useState<'light' | 'dark'>('light')

const toggleTheme = () => {
  const newTheme = theme === 'light' ? 'dark' : 'light'
  setTheme(newTheme)
  document.documentElement.classList.toggle('dark')
}
```

## 📱 Responsive Design

### Breakpoints
```tsx
// Mobile First
className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
className="flex flex-col md:flex-row"
className="hidden md:block" // Desktop only
className="md:hidden" // Mobile only
```

## 🎨 Color Usage Examples

### Status Colors
```tsx
// Success
<Badge className="bg-green-500">Active</Badge>

// Warning
<Badge variant="outline" className="border-yellow-500">Pending</Badge>

// Error
<Badge variant="destructive">Failed</Badge>

// Info
<Badge variant="secondary">Info</Badge>
```

### Chart Colors (for Analytics)
```typescript
const chartColors = {
  primary: "hsl(var(--primary))",
  secondary: "hsl(var(--secondary))",
  success: "#10b981",
  warning: "#f59e0b",
  error: "#ef4444",
}
```

## 🚀 API Integration Pattern

```typescript
// Example: Fetching habits
const [habits, setHabits] = useState<Habit[]>([])
const [loading, setLoading] = useState(true)

useEffect(() => {
  const fetchHabits = async () => {
    try {
      const data = await habitService.getAll(userId)
      setHabits(data)
    } catch (error) {
      console.error('Failed to fetch habits:', error)
    } finally {
      setLoading(false)
    }
  }
  fetchHabits()
}, [userId])
```

## 🎭 Design Inspiration
- **Notion**: Clean, minimal cards with subtle borders
- **Duolingo**: Gamified progress, streaks, colorful badges
- **Linear**: Smooth animations, modern UI
- **shadcn/ui**: Component patterns and styling

## 📝 Notes
- Always use semantic HTML
- Ensure accessibility (aria-labels, keyboard navigation)
- Keep components small and focused
- Use React hooks for state management
- Implement error boundaries for robustness
- Add loading states for async operations

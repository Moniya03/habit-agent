# Component Usage Examples

This file contains code snippets for common UI patterns in HabitCoach AI.

## 🎴 Cards

### Basic Card
```tsx
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

<Card>
  <CardHeader>
    <CardTitle>Card Title</CardTitle>
    <CardDescription>Optional description</CardDescription>
  </CardHeader>
  <CardContent>
    <p>Card content goes here</p>
  </CardContent>
</Card>
```

### Stat Card
```tsx
<Card>
  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
    <CardTitle className="text-sm font-medium">Metric Name</CardTitle>
    <TrendingUp className="h-4 w-4 text-muted-foreground" />
  </CardHeader>
  <CardContent>
    <div className="text-2xl font-bold">42</div>
    <p className="text-xs text-muted-foreground">Description</p>
  </CardContent>
</Card>
```

## 🔘 Buttons

### Primary Button
```tsx
import { Button } from '@/components/ui/button';
import { Plus } from 'lucide-react';

<Button>
  <Plus className="w-4 h-4 mr-2" />
  New Item
</Button>
```

### Button Variants
```tsx
<Button variant="default">Default</Button>
<Button variant="outline">Outline</Button>
<Button variant="ghost">Ghost</Button>
<Button variant="destructive">Delete</Button>
<Button variant="secondary">Secondary</Button>
```

### Button Sizes
```tsx
<Button size="sm">Small</Button>
<Button size="default">Default</Button>
<Button size="lg">Large</Button>
<Button size="icon">
  <Settings className="h-4 w-4" />
</Button>
```

## 📝 Forms

### Input Field
```tsx
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

<div className="space-y-2">
  <Label htmlFor="name">Name</Label>
  <Input
    id="name"
    placeholder="Enter name..."
    value={value}
    onChange={(e) => setValue(e.target.value)}
  />
</div>
```

### Textarea
```tsx
import { Textarea } from '@/components/ui/textarea';

<div className="space-y-2">
  <Label htmlFor="notes">Notes</Label>
  <Textarea
    id="notes"
    placeholder="Add your notes..."
    rows={4}
    value={notes}
    onChange={(e) => setNotes(e.target.value)}
  />
</div>
```

### Select Dropdown
```tsx
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

<Select value={selected} onValueChange={setSelected}>
  <SelectTrigger>
    <SelectValue placeholder="Select option..." />
  </SelectTrigger>
  <SelectContent>
    <SelectItem value="option1">Option 1</SelectItem>
    <SelectItem value="option2">Option 2</SelectItem>
    <SelectItem value="option3">Option 3</SelectItem>
  </SelectContent>
</Select>
```

## 🪟 Dialogs

### Basic Dialog
```tsx
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';

<Dialog open={isOpen} onOpenChange={setIsOpen}>
  <DialogTrigger asChild>
    <Button>Open Dialog</Button>
  </DialogTrigger>
  <DialogContent>
    <DialogHeader>
      <DialogTitle>Dialog Title</DialogTitle>
      <DialogDescription>
        Dialog description or instructions
      </DialogDescription>
    </DialogHeader>
    <div className="space-y-4">
      {/* Dialog content */}
    </div>
  </DialogContent>
</Dialog>
```

### Form Dialog
```tsx
<Dialog open={isOpen} onOpenChange={setIsOpen}>
  <DialogContent>
    <DialogHeader>
      <DialogTitle>Create New Item</DialogTitle>
      <DialogDescription>Fill in the details below</DialogDescription>
    </DialogHeader>
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="name">Name</Label>
        <Input id="name" required />
      </div>

      <div className="flex justify-end gap-2">
        <Button type="button" variant="outline" onClick={() => setIsOpen(false)}>
          Cancel
        </Button>
        <Button type="submit">Create</Button>
      </div>
    </form>
  </DialogContent>
</Dialog>
```

## 🏷️ Badges

```tsx
import { Badge } from '@/components/ui/badge';

<Badge>Default</Badge>
<Badge variant="secondary">Secondary</Badge>
<Badge variant="outline">Outline</Badge>
<Badge variant="destructive">Destructive</Badge>

{/* Custom colors */}
<Badge className="bg-green-500">Success</Badge>
<Badge className="bg-blue-500">Info</Badge>
```

## 📊 Progress

```tsx
import { Progress } from '@/components/ui/progress';

<div className="space-y-2">
  <div className="flex justify-between text-sm">
    <span>Progress</span>
    <span className="font-semibold">75%</span>
  </div>
  <Progress value={75} />
</div>
```

## 📑 Tabs

```tsx
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

<Tabs defaultValue="tab1">
  <TabsList>
    <TabsTrigger value="tab1">Tab 1</TabsTrigger>
    <TabsTrigger value="tab2">Tab 2</TabsTrigger>
    <TabsTrigger value="tab3">Tab 3</TabsTrigger>
  </TabsList>

  <TabsContent value="tab1">
    <p>Tab 1 content</p>
  </TabsContent>

  <TabsContent value="tab2">
    <p>Tab 2 content</p>
  </TabsContent>

  <TabsContent value="tab3">
    <p>Tab 3 content</p>
  </TabsContent>
</Tabs>
```

## 🎨 Common Layouts

### Grid Layout
```tsx
{/* 4-column grid on desktop, 2 on tablet, 1 on mobile */}
<div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
  <Card>Card 1</Card>
  <Card>Card 2</Card>
  <Card>Card 3</Card>
  <Card>Card 4</Card>
</div>
```

### Flex Layout
```tsx
<div className="flex items-center justify-between">
  <div>
    <h1 className="text-3xl font-bold">Page Title</h1>
    <p className="text-muted-foreground">Description</p>
  </div>
  <Button>Action</Button>
</div>
```

### Stack Layout
```tsx
<div className="space-y-4">
  <Card>Item 1</Card>
  <Card>Item 2</Card>
  <Card>Item 3</Card>
</div>
```

## 🎭 Loading States

### Skeleton Loader
```tsx
{loading ? (
  <div className="grid gap-4 md:grid-cols-2">
    {[1, 2, 3, 4].map((i) => (
      <Card key={i} className="animate-pulse">
        <CardHeader>
          <div className="h-6 bg-muted rounded w-3/4" />
          <div className="h-4 bg-muted rounded w-1/2 mt-2" />
        </CardHeader>
      </Card>
    ))}
  </div>
) : (
  <div className="grid gap-4 md:grid-cols-2">
    {items.map((item) => (
      <Card key={item.id}>...</Card>
    ))}
  </div>
)}
```

### Loading Spinner
```tsx
{loading && (
  <div className="flex items-center gap-2">
    <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin" />
    <span>Loading...</span>
  </div>
)}
```

## 📭 Empty States

```tsx
{items.length === 0 ? (
  <Card>
    <CardContent className="pt-6">
      <div className="text-center py-12">
        <Target className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
        <h3 className="text-lg font-semibold mb-2">No items yet</h3>
        <p className="text-muted-foreground mb-6">
          Get started by creating your first item
        </p>
        <Button onClick={handleCreate}>
          <Plus className="w-4 h-4 mr-2" />
          Create Item
        </Button>
      </div>
    </CardContent>
  </Card>
) : (
  // Show items
)}
```

## ✅ Success/Error Messages

```tsx
{successMessage && (
  <Card className="bg-green-500/10 border-green-500/20">
    <CardContent className="pt-6">
      <p className="text-center font-semibold text-green-700 dark:text-green-400">
        {successMessage}
      </p>
    </CardContent>
  </Card>
)}

{errorMessage && (
  <Card className="bg-red-500/10 border-red-500/20">
    <CardContent className="pt-6">
      <p className="text-center font-semibold text-red-700 dark:text-red-400">
        {errorMessage}
      </p>
    </CardContent>
  </Card>
)}
```

## 🔍 Search/Filter

```tsx
<div className="flex gap-2">
  <Input
    placeholder="Search..."
    value={search}
    onChange={(e) => setSearch(e.target.value)}
    className="flex-1"
  />
  <Select value={filter} onValueChange={setFilter}>
    <SelectTrigger className="w-[180px]">
      <SelectValue placeholder="Filter by..." />
    </SelectTrigger>
    <SelectContent>
      <SelectItem value="all">All</SelectItem>
      <SelectItem value="active">Active</SelectItem>
      <SelectItem value="inactive">Inactive</SelectItem>
    </SelectContent>
  </Select>
</div>
```

## 🎯 Icon Buttons

```tsx
import { Pencil, Trash2, MoreVertical } from 'lucide-react';

<div className="flex gap-1">
  <Button variant="ghost" size="icon" onClick={handleEdit}>
    <Pencil className="w-4 h-4" />
  </Button>
  <Button variant="ghost" size="icon" onClick={handleDelete}>
    <Trash2 className="w-4 h-4 text-destructive" />
  </Button>
  <Button variant="ghost" size="icon">
    <MoreVertical className="w-4 h-4" />
  </Button>
</div>
```

## 🌙 Theme Usage

```tsx
{/* Use theme-aware classes */}
<div className="bg-background text-foreground">
  <h1 className="text-primary">Heading</h1>
  <p className="text-muted-foreground">Description</p>
  <div className="border border-border rounded-lg p-4">
    Content
  </div>
</div>
```

## 📱 Responsive Utilities

```tsx
{/* Hide on mobile */}
<div className="hidden md:block">Desktop only</div>

{/* Show only on mobile */}
<div className="md:hidden">Mobile only</div>

{/* Responsive flex direction */}
<div className="flex flex-col md:flex-row gap-4">
  <div>Item 1</div>
  <div>Item 2</div>
</div>

{/* Responsive text sizes */}
<h1 className="text-2xl md:text-3xl lg:text-4xl">
  Responsive Heading
</h1>
```

---

These patterns are used throughout the HabitCoach AI frontend. Copy and adapt them for new features!

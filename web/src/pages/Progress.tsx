import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { habitService, progressService } from "@/services/api";
import type { Habit, ProgressCreate } from "@/types";
import {
  Calendar,
  CheckCircle2,
  Frown,
  Meh,
  Smile,
  XCircle,
} from "lucide-react";
import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";

const MOCK_USER_ID = "507f1f77bcf86cd799439011";

const SENTIMENTS = [
  { value: "motivated", label: "Motivated", icon: Smile },
  { value: "neutral", label: "Neutral", icon: Meh },
  { value: "struggling", label: "Struggling", icon: Frown },
  { value: "accomplished", label: "Accomplished", icon: CheckCircle2 },
];

export function Progress() {
  const [searchParams] = useSearchParams();
  const [habits, setHabits] = useState<Habit[]>([]);
  const [selectedHabit, setSelectedHabit] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [formData, setFormData] = useState<ProgressCreate>({
    user_id: MOCK_USER_ID,
    habit_id: "",
    completed: true,
    sentiment: "neutral",
    notes: "",
  });

  useEffect(() => {
    loadHabits();
  }, []);

  useEffect(() => {
    const habitId = searchParams.get("habit");
    if (habitId) {
      setSelectedHabit(habitId);
      setFormData({ ...formData, habit_id: habitId });
    }
  }, [searchParams]);

  const loadHabits = async () => {
    try {
      setLoading(true);
      const data = await habitService.getActive(MOCK_USER_ID);
      setHabits(data);
      if (data.length > 0 && !selectedHabit) {
        setSelectedHabit(data[0].id);
        setFormData({ ...formData, habit_id: data[0].id });
      }
    } catch (error) {
      console.error("Error loading habits:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (completed: boolean) => {
    try {
      const submitData = {
        ...formData,
        habit_id: selectedHabit,
        completed,
        log_date: new Date().toISOString().split("T")[0],
      };
      await progressService.logProgress(submitData);

      // Reset form
      setFormData({
        ...formData,
        sentiment: "neutral",
        notes: "",
      });

      alert(
        `Progress logged successfully! ${
          completed ? "✓ Completed" : "✗ Skipped"
        }`
      );
    } catch (error) {
      console.error("Error logging progress:", error);
      alert("Error logging progress. Please try again.");
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-3xl font-bold">Log Progress</h1>
        <Card className="animate-pulse">
          <CardHeader>
            <div className="h-6 bg-muted rounded w-1/3" />
          </CardHeader>
        </Card>
      </div>
    );
  }

  if (habits.length === 0) {
    return (
      <div className="space-y-6">
        <h1 className="text-3xl font-bold">Log Progress</h1>
        <Card>
          <CardContent className="pt-6">
            <div className="text-center py-12">
              <Calendar className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
              <h3 className="text-lg font-semibold mb-2">No habits to track</h3>
              <p className="text-muted-foreground">
                Create a habit first to start logging progress
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  const currentHabit = habits.find((h) => h.id === selectedHabit);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Log Progress</h1>
        <p className="text-muted-foreground mt-1">
          Track your daily habit completion
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Habit Selection */}
        <div className="lg:col-span-1">
          <Card>
            <CardHeader>
              <CardTitle>Select Habit</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {habits.map((habit) => (
                <button
                  key={habit.id}
                  onClick={() => {
                    setSelectedHabit(habit.id);
                    setFormData({ ...formData, habit_id: habit.id });
                  }}
                  className={`w-full text-left p-3 rounded-lg border transition-colors ${
                    selectedHabit === habit.id
                      ? "border-primary bg-primary/10"
                      : "border-border hover:bg-accent"
                  }`}
                >
                  <div className="font-semibold">{habit.name}</div>
                  {habit.category && (
                    <Badge variant="secondary" className="mt-1">
                      {habit.category}
                    </Badge>
                  )}
                </button>
              ))}
            </CardContent>
          </Card>
        </div>

        {/* Progress Form */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Log Today's Progress</CardTitle>
              <CardDescription>
                {currentHabit?.name} -{" "}
                {new Date().toLocaleDateString("en-US", {
                  weekday: "long",
                  year: "numeric",
                  month: "long",
                  day: "numeric",
                })}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Completion Status */}
              <div className="grid grid-cols-2 gap-4">
                <Button
                  size="lg"
                  variant={formData.completed ? "default" : "outline"}
                  onClick={() => setFormData({ ...formData, completed: true })}
                  className="h-24"
                >
                  <div className="text-center">
                    <CheckCircle2 className="w-8 h-8 mx-auto mb-2" />
                    <div className="font-semibold">Completed</div>
                  </div>
                </Button>
                <Button
                  size="lg"
                  variant={!formData.completed ? "default" : "outline"}
                  onClick={() => setFormData({ ...formData, completed: false })}
                  className="h-24"
                >
                  <div className="text-center">
                    <XCircle className="w-8 h-8 mx-auto mb-2" />
                    <div className="font-semibold">Skipped</div>
                  </div>
                </Button>
              </div>

              {/* Sentiment */}
              <div className="space-y-2">
                <Label>How are you feeling?</Label>
                <Select
                  value={formData.sentiment}
                  onValueChange={(value) =>
                    setFormData({ ...formData, sentiment: value as any })
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {SENTIMENTS.map((sentiment) => (
                      <SelectItem key={sentiment.value} value={sentiment.value}>
                        <div className="flex items-center gap-2">
                          <sentiment.icon className="w-4 h-4" />
                          {sentiment.label}
                        </div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Notes */}
              <div className="space-y-2">
                <Label htmlFor="notes">Notes (Optional)</Label>
                <Textarea
                  id="notes"
                  value={formData.notes}
                  onChange={(e) =>
                    setFormData({ ...formData, notes: e.target.value })
                  }
                  placeholder="How did it go? Any reflections?"
                  rows={4}
                />
              </div>

              {/* Submit */}
              <Button
                size="lg"
                className="w-full"
                onClick={() => handleSubmit(formData.completed)}
              >
                Log Progress
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

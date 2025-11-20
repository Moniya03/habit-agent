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
  Loader2,
  Meh,
  Smile,
  Sparkles,
  TrendingUp,
  XCircle,
} from "lucide-react";
import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { toast } from "sonner";

const SENTIMENTS = [
  {
    value: "motivated",
    label: "Motivated",
    icon: Smile,
    color: "text-green-500",
  },
  { value: "neutral", label: "Neutral", icon: Meh, color: "text-blue-500" },
  {
    value: "struggling",
    label: "Struggling",
    icon: Frown,
    color: "text-orange-500",
  },
  {
    value: "accomplished",
    label: "Accomplished",
    icon: Sparkles,
    color: "text-purple-500",
  },
];

export function Progress() {
  const [searchParams] = useSearchParams();
  const [habits, setHabits] = useState<Habit[]>([]);
  const [selectedHabit, setSelectedHabit] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [formData, setFormData] = useState<ProgressCreate>({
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
    if (habitId && habits.length > 0) {
      setSelectedHabit(habitId);
      setFormData((prev) => ({ ...prev, habit_id: habitId }));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams, habits]);

  const loadHabits = async () => {
    try {
      setLoading(true);
      const data = await habitService.getActive();
      setHabits(data);

      // Auto-select first habit if none selected
      if (data.length > 0 && !selectedHabit) {
        setSelectedHabit(data[0].id);
        setFormData((prev) => ({ ...prev, habit_id: data[0].id }));
      }
    } catch (error) {
      console.error("Error loading habits:", error);
      toast.error("Failed to load habits", {
        description: "Please try refreshing the page",
      });
    } finally {
      setLoading(false);
    }
  };

  const handleHabitSelect = (habitId: string) => {
    setSelectedHabit(habitId);
    setFormData((prev) => ({ ...prev, habit_id: habitId }));
  };

  const handleSubmit = async (completed: boolean) => {
    if (!selectedHabit) {
      toast.error("Please select a habit");
      return;
    }

    try {
      setSubmitting(true);

      const submitData: ProgressCreate = {
        habit_id: selectedHabit,
        completed,
        log_date: new Date().toISOString().split("T")[0],
        sentiment: formData.sentiment,
        notes: formData.notes?.trim() || undefined,
      };

      const result = await progressService.logProgress(submitData);

      // Success feedback
      toast.success(completed ? "Progress logged! 🎉" : "Progress updated", {
        description: completed
          ? `Keep up the great work on ${currentHabit?.name}!`
          : `No worries, you'll get it next time!`,
      });

      // Reset form
      setFormData((prev) => ({
        ...prev,
        sentiment: "neutral",
        notes: "",
      }));

      // Reload habits to get updated streak info
      await loadHabits();

      console.log("Progress logged successfully:", result);
    } catch (error) {
      console.error("Error logging progress:", error);

      // Detailed error handling
      if (error && typeof error === "object") {
        const axiosError = error as any;
        if (axiosError.response) {
          const errorMessage =
            axiosError.response.data?.detail ||
            axiosError.response.data?.message ||
            "Failed to log progress";

          toast.error("Error logging progress", {
            description: errorMessage,
          });
        } else if (axiosError.request) {
          toast.error("Network error", {
            description:
              "Unable to reach the server. Please check your connection.",
          });
        } else {
          toast.error("Unexpected error", {
            description: "Please try again later",
          });
        }
      } else {
        toast.error("Error logging progress", {
          description: "Please try again",
        });
      }
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold">Log Progress</h1>
          <p className="text-muted-foreground mt-1">
            Track your daily habit completion
          </p>
        </div>
        <Card className="animate-pulse">
          <CardHeader>
            <div className="h-6 bg-muted rounded w-1/3" />
            <div className="h-4 bg-muted rounded w-1/2 mt-2" />
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="h-24 bg-muted rounded" />
              <div className="h-12 bg-muted rounded" />
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (habits.length === 0) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold">Log Progress</h1>
          <p className="text-muted-foreground mt-1">
            Track your daily habit completion
          </p>
        </div>
        <Card>
          <CardContent className="pt-6">
            <div className="text-center py-12">
              <Calendar className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
              <h3 className="text-lg font-semibold mb-2">No active habits</h3>
              <p className="text-muted-foreground mb-4">
                Create a habit first to start logging progress
              </p>
              <Button onClick={() => (window.location.href = "/habits")}>
                Create Your First Habit
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  const currentHabit = habits.find((h) => h.id === selectedHabit);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold">Log Progress</h1>
        <p className="text-muted-foreground mt-1">
          Track your daily habit completion and build consistency
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Habit Selection Sidebar */}
        <div className="lg:col-span-1">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="w-5 h-5" />
                Your Habits
              </CardTitle>
              <CardDescription>Select a habit to log progress</CardDescription>
            </CardHeader>
            <CardContent className="space-y-2">
              {habits.map((habit) => (
                <button
                  key={habit.id}
                  onClick={() => handleHabitSelect(habit.id)}
                  disabled={submitting}
                  className={`w-full text-left p-4 rounded-lg border transition-all ${
                    selectedHabit === habit.id
                      ? "border-primary bg-primary/10 shadow-sm"
                      : "border-border hover:bg-accent hover:border-accent-foreground/20"
                  } ${submitting ? "opacity-50 cursor-not-allowed" : ""}`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <div className="font-semibold truncate">{habit.name}</div>
                      {habit.goal && (
                        <p className="text-sm text-muted-foreground mt-1 line-clamp-2">
                          {habit.goal}
                        </p>
                      )}
                      {habit.category && (
                        <Badge variant="secondary" className="mt-2">
                          {habit.category}
                        </Badge>
                      )}
                    </div>
                    {selectedHabit === habit.id && (
                      <CheckCircle2 className="w-5 h-5 text-primary flex-shrink-0" />
                    )}
                  </div>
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
                {currentHabit?.name} •{" "}
                {new Date().toLocaleDateString("en-US", {
                  weekday: "long",
                  month: "long",
                  day: "numeric",
                  year: "numeric",
                })}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Completion Status */}
              <div className="space-y-3">
                <Label className="text-base">
                  Did you complete this habit today?
                </Label>
                <div className="grid grid-cols-2 gap-4">
                  <Button
                    type="button"
                    size="lg"
                    variant={formData.completed ? "default" : "outline"}
                    onClick={() =>
                      setFormData((prev) => ({ ...prev, completed: true }))
                    }
                    disabled={submitting}
                    className="h-28 flex flex-col items-center justify-center gap-2 transition-all hover:scale-[1.02]"
                  >
                    <CheckCircle2 className="w-10 h-10" />
                    <span className="font-semibold text-base">Completed</span>
                    <span className="text-xs opacity-80">Yes, I did it!</span>
                  </Button>
                  <Button
                    type="button"
                    size="lg"
                    variant={!formData.completed ? "default" : "outline"}
                    onClick={() =>
                      setFormData((prev) => ({ ...prev, completed: false }))
                    }
                    disabled={submitting}
                    className="h-28 flex flex-col items-center justify-center gap-2 transition-all hover:scale-[1.02]"
                  >
                    <XCircle className="w-10 h-10" />
                    <span className="font-semibold text-base">Skipped</span>
                    <span className="text-xs opacity-80">Not today</span>
                  </Button>
                </div>
              </div>

              {/* Sentiment Selection */}
              <div className="space-y-3">
                <Label htmlFor="sentiment" className="text-base">
                  How are you feeling?
                </Label>
                <Select
                  value={formData.sentiment}
                  onValueChange={(value) =>
                    setFormData((prev) => ({
                      ...prev,
                      sentiment: value as ProgressCreate["sentiment"],
                    }))
                  }
                  disabled={submitting}
                >
                  <SelectTrigger id="sentiment" className="h-12">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {SENTIMENTS.map((sentiment) => (
                      <SelectItem
                        key={sentiment.value}
                        value={sentiment.value}
                        className="py-3"
                      >
                        <div className="flex items-center gap-3">
                          <sentiment.icon
                            className={`w-5 h-5 ${sentiment.color}`}
                          />
                          <span className="font-medium">{sentiment.label}</span>
                        </div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Notes */}
              <div className="space-y-3">
                <Label htmlFor="notes" className="text-base">
                  Notes (Optional)
                </Label>
                <Textarea
                  id="notes"
                  value={formData.notes}
                  onChange={(e) =>
                    setFormData((prev) => ({ ...prev, notes: e.target.value }))
                  }
                  placeholder="How did it go? Any reflections or insights?"
                  rows={4}
                  disabled={submitting}
                  className="resize-none"
                />
                <p className="text-sm text-muted-foreground">
                  Share your thoughts, challenges, or wins
                </p>
              </div>

              {/* Submit Button */}
              <Button
                type="button"
                size="lg"
                className="w-full h-12 text-base font-semibold"
                onClick={() => handleSubmit(formData.completed)}
                disabled={submitting || !selectedHabit}
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                    Saving...
                  </>
                ) : (
                  <>
                    <CheckCircle2 className="w-5 h-5 mr-2" />
                    Log Progress
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

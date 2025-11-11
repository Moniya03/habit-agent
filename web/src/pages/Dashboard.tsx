import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { habitService, progressService } from "@/services/api";
import type { Habit } from "@/types";
import {
  CheckCircle2,
  Flame,
  MessageSquare,
  Plus,
  Target,
  TrendingUp,
} from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

// Mock user ID - replace with actual auth
const MOCK_USER_ID = "507f1f77bcf86cd799439011";

export function Dashboard() {
  const [habits, setHabits] = useState<Habit[]>([]);
  const [todayProgress, setTodayProgress] = useState<Map<string, boolean>>(
    new Map()
  );
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    totalHabits: 0,
    activeStreaks: 0,
    completionRate: 0,
    todayCompleted: 0,
  });

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      // Load active habits
      const habitsData = await habitService.getActive(MOCK_USER_ID);
      setHabits(habitsData);

      // Calculate stats
      let totalStreaks = 0;
      let totalRate = 0;
      const today = new Date().toISOString().split("T")[0];
      const progressMap = new Map<string, boolean>();

      for (const habit of habitsData) {
        try {
          const progress = await progressService.getHabitProgress(habit.id);
          totalStreaks += progress.current_streak > 0 ? 1 : 0;
          totalRate += progress.completion_rate;

          // Check if logged today
          const todayLog = progress.recent_logs?.find(
            (log) => log.log_date === today
          );
          if (todayLog) {
            progressMap.set(habit.id, todayLog.completed);
          }
        } catch (error) {
          console.error(`Error loading progress for habit ${habit.id}:`, error);
        }
      }

      setTodayProgress(progressMap);
      setStats({
        totalHabits: habitsData.length,
        activeStreaks: totalStreaks,
        completionRate:
          habitsData.length > 0 ? Math.round(totalRate / habitsData.length) : 0,
        todayCompleted: Array.from(progressMap.values()).filter(Boolean).length,
      });
    } catch (error) {
      console.error("Error loading dashboard:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i} className="animate-pulse">
              <CardHeader className="space-y-2">
                <div className="h-4 bg-muted rounded w-1/2" />
                <div className="h-8 bg-muted rounded w-3/4" />
              </CardHeader>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="text-muted-foreground mt-1">
            Welcome back! Here's your habit overview
          </p>
        </div>
        <Link to="/habits">
          <Button>
            <Plus className="w-4 h-4 mr-2" />
            New Habit
          </Button>
        </Link>
      </div>

      {/* Stats Overview */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Habits</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.totalHabits}</div>
            <p className="text-xs text-muted-foreground">Active tracking</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Active Streaks
            </CardTitle>
            <Flame className="h-4 w-4 text-orange-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.activeStreaks}</div>
            <p className="text-xs text-muted-foreground">Habits on fire</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Completion Rate
            </CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.completionRate}%</div>
            <p className="text-xs text-muted-foreground">Overall average</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Today's Progress
            </CardTitle>
            <CheckCircle2 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {stats.todayCompleted}/{stats.totalHabits}
            </div>
            <p className="text-xs text-muted-foreground">Completed today</p>
          </CardContent>
        </Card>
      </div>

      {/* Today's Habits */}
      <Card>
        <CardHeader>
          <CardTitle>Today's Habits</CardTitle>
          <CardDescription>Track your progress for today</CardDescription>
        </CardHeader>
        <CardContent>
          {habits.length === 0 ? (
            <div className="text-center py-8">
              <Target className="w-12 h-12 mx-auto text-muted-foreground mb-3" />
              <p className="text-muted-foreground mb-4">No habits yet</p>
              <Link to="/habits">
                <Button>Create Your First Habit</Button>
              </Link>
            </div>
          ) : (
            <div className="space-y-4">
              {habits.map((habit) => {
                const isCompleted = todayProgress.get(habit.id) ?? false;
                return (
                  <div
                    key={habit.id}
                    className="flex items-center justify-between p-4 border border-border rounded-lg hover:bg-accent/50 transition-colors"
                  >
                    <div className="flex items-center gap-4 flex-1">
                      <div
                        className={`w-10 h-10 rounded-full flex items-center justify-center ${
                          isCompleted
                            ? "bg-primary text-primary-foreground"
                            : "bg-muted text-muted-foreground"
                        }`}
                      >
                        {isCompleted ? (
                          <CheckCircle2 className="w-5 h-5" />
                        ) : (
                          <Target className="w-5 h-5" />
                        )}
                      </div>
                      <div className="flex-1">
                        <h3 className="font-semibold">{habit.name}</h3>
                        {habit.goal && (
                          <p className="text-sm text-muted-foreground">
                            {habit.goal}
                          </p>
                        )}
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      {habit.time_preference && (
                        <Badge variant="outline">{habit.time_preference}</Badge>
                      )}
                      {habit.category && (
                        <Badge variant="secondary">{habit.category}</Badge>
                      )}
                      <Link to={`/progress?habit=${habit.id}`}>
                        <Button
                          variant={isCompleted ? "outline" : "default"}
                          size="sm"
                        >
                          {isCompleted ? "Logged" : "Log Progress"}
                        </Button>
                      </Link>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card className="hover:shadow-lg transition-shadow cursor-pointer">
          <Link to="/habits">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Target className="w-5 h-5 text-primary" />
                Manage Habits
              </CardTitle>
              <CardDescription>
                Create, edit, or archive your habits
              </CardDescription>
            </CardHeader>
          </Link>
        </Card>

        <Card className="hover:shadow-lg transition-shadow cursor-pointer">
          <Link to="/analytics">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-primary" />
                View Analytics
              </CardTitle>
              <CardDescription>
                Track your progress and insights
              </CardDescription>
            </CardHeader>
          </Link>
        </Card>

        <Card className="hover:shadow-lg transition-shadow cursor-pointer">
          <Link to="/chat">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-primary" />
                AI Coach
              </CardTitle>
              <CardDescription>Get personalized motivation</CardDescription>
            </CardHeader>
          </Link>
        </Card>
      </div>
    </div>
  );
}

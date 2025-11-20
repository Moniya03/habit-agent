import { LoadingSkeleton } from "@/components/dashboard/LoadingSkeleton";
import { StatsCard } from "@/components/dashboard/StatsCard";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { habitService } from "@/services/api";
import type { Habit } from "@/types";
import { motion } from "framer-motion";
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
import { toast } from "sonner";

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
      const habitsData = await habitService.getActive();
      setHabits(habitsData);

      // Calculate stats from habits (they now include streak data)
      let totalStreaks = 0;
      let totalCompletions = 0;
      const today = new Date().toISOString().split("T")[0];
      const progressMap = new Map<string, boolean>();

      for (const habit of habitsData) {
        try {
          // Count active streaks directly from habit
          totalStreaks += habit.current_streak > 0 ? 1 : 0;
          totalCompletions += habit.total_completions || 0;

          // Check if logged today by comparing last_completed_at
          const lastCompleted = habit.last_completed_at?.split("T")[0];
          if (lastCompleted === today) {
            progressMap.set(habit.id, true);
          }
        } catch (error) {
          console.error(`Error processing habit ${habit.id}:`, error);
        }
      }

      setTodayProgress(progressMap);

      // Calculate average completion rate from total completions
      const avgCompletions =
        habitsData.length > 0
          ? Math.round(totalCompletions / habitsData.length)
          : 0;

      setStats({
        totalHabits: habitsData.length,
        activeStreaks: totalStreaks,
        completionRate: Math.min(100, avgCompletions * 2), // Rough estimate
        todayCompleted: Array.from(progressMap.values()).filter(Boolean).length,
      });
    } catch (error) {
      console.error("Error loading dashboard:", error);
      toast.error("Failed to load dashboard data");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="space-y-2">
          <div className="h-8 bg-muted rounded w-48 animate-pulse" />
          <div className="h-4 bg-muted rounded w-64 animate-pulse" />
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <LoadingSkeleton count={4} type="stat" />
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          <LoadingSkeleton count={6} type="card" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="text-muted-foreground mt-1">
            Welcome back! Here's your habit overview
          </p>
        </div>
        <Button asChild>
          <Link to="/habits">
            <Plus className="w-4 h-4 mr-2" />
            New Habit
          </Link>
        </Button>
      </motion.div>

      {/* Stats Overview */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Total Habits"
          value={stats.totalHabits}
          icon={Target}
          description="Active tracking"
          delay={0}
        />
        <StatsCard
          title="Active Streaks"
          value={stats.activeStreaks}
          icon={Flame}
          description="Habits on fire"
          trend={stats.activeStreaks > 0 ? "up" : "neutral"}
          delay={0.1}
        />
        <StatsCard
          title="Completion Rate"
          value={`${stats.completionRate}%`}
          icon={TrendingUp}
          description="Overall average"
          trend={
            stats.completionRate >= 70
              ? "up"
              : stats.completionRate >= 40
              ? "neutral"
              : "down"
          }
          delay={0.2}
        />
        <StatsCard
          title="Today's Progress"
          value={`${stats.todayCompleted}/${stats.totalHabits}`}
          icon={CheckCircle2}
          description="Completed today"
          delay={0.3}
        />
      </div>

      {/* Today's Habits */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, delay: 0.4 }}
      >
        <Card>
          <CardHeader>
            <CardTitle>Today's Habits</CardTitle>
            <CardDescription>Track your progress for today</CardDescription>
          </CardHeader>
          <CardContent>
            {habits.length === 0 ? (
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="text-center py-12"
              >
                <Target className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
                <h3 className="text-lg font-semibold mb-2">No habits yet</h3>
                <p className="text-muted-foreground mb-6">
                  Start building better habits today
                </p>
                <Button asChild>
                  <Link to="/habits">
                    <Plus className="w-4 h-4 mr-2" />
                    Create Your First Habit
                  </Link>
                </Button>
              </motion.div>
            ) : (
              <div className="space-y-4">
                {habits.map((habit, index) => {
                  const isCompleted = todayProgress.get(habit.id) ?? false;
                  return (
                    <motion.div
                      key={habit.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.3, delay: 0.05 * index }}
                      whileHover={{ scale: 1.01, x: 4 }}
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
                        {habit.current_streak > 0 && (
                          <Badge variant="default" className="gap-1">
                            <Flame className="w-3 h-3" />
                            {habit.current_streak} day
                            {habit.current_streak !== 1 ? "s" : ""}
                          </Badge>
                        )}
                        {habit.time_preference && (
                          <Badge variant="outline">
                            {habit.time_preference}
                          </Badge>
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
                    </motion.div>
                  );
                })}
              </div>
            )}
          </CardContent>
        </Card>
      </motion.div>

      {/* Quick Actions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, delay: 0.5 }}
        className="grid gap-4 md:grid-cols-3"
      >
        <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }}>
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
        </motion.div>

        <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }}>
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
        </motion.div>

        <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }}>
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
        </motion.div>
      </motion.div>
    </div>
  );
}

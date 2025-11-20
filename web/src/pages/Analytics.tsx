import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  analyticsService,
  habitService,
  progressService,
} from "@/services/api";
import type { Habit, HabitProgress, RLStats } from "@/types";
import { Award, Calendar, Flame, Target, TrendingUp } from "lucide-react";
import { useEffect, useState } from "react";

export function Analytics() {
  const [habits, setHabits] = useState<Habit[]>([]);
  const [habitProgress, setHabitProgress] = useState<
    Map<string, HabitProgress>
  >(new Map());
  const [rlStats, setRLStats] = useState<Map<string, RLStats>>(new Map());
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    try {
      setLoading(true);
      const habitsData = await habitService.getAll();
      setHabits(habitsData);

      const progressMap = new Map<string, HabitProgress>();
      const statsMap = new Map<string, RLStats>();

      for (const habit of habitsData) {
        try {
          // Get full progress data from API
          const progress = await progressService.getHabitProgress(habit.id);

          // If API returns 0 logs but habit has completions, use habit data
          if (progress.total_logs === 0 && habit.total_completions > 0) {
            progressMap.set(habit.id, {
              habit_id: habit.id,
              habit_name: habit.name,
              current_streak: habit.current_streak || 0,
              longest_streak: habit.best_streak || 0,
              total_logs: habit.total_completions || 0,
              completed_count: habit.total_completions || 0,
              completion_rate: habit.total_completions > 0 ? 100 : 0,
              recent_logs: progress.recent_logs || [],
            });
          } else {
            progressMap.set(habit.id, progress);
          }

          // Get RL stats
          const stats = await analyticsService.getRLStats(habit.id);
          statsMap.set(habit.id, stats);
        } catch (error) {
          console.error(
            `Error loading analytics for habit ${habit.id}:`,
            error
          );
          // Fallback: use habit's built-in streak data
          progressMap.set(habit.id, {
            habit_id: habit.id,
            habit_name: habit.name,
            current_streak: habit.current_streak || 0,
            longest_streak: habit.best_streak || 0,
            total_logs: habit.total_completions || 0,
            completed_count: habit.total_completions || 0,
            completion_rate: habit.total_completions > 0 ? 100 : 0,
            recent_logs: [],
          });
        }
      }

      setHabitProgress(progressMap);
      setRLStats(statsMap);
    } catch (error) {
      console.error("Error loading analytics:", error);
    } finally {
      setLoading(false);
    }
  };

  const calculateOverallStats = () => {
    let totalLogs = 0;
    let totalCompleted = 0;
    let maxStreak = 0;
    let activeStreaks = 0;

    habitProgress.forEach((progress) => {
      totalLogs += progress.total_logs;
      totalCompleted += progress.completed_count;
      if (progress.longest_streak > maxStreak) {
        maxStreak = progress.longest_streak;
      }
      if (progress.current_streak > 0) {
        activeStreaks++;
      }
    });

    const completionRate =
      totalLogs > 0 ? Math.round((totalCompleted / totalLogs) * 100) : 0;

    return {
      totalLogs,
      totalCompleted,
      completionRate,
      maxStreak,
      activeStreaks,
    };
  };

  const stats = calculateOverallStats();

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-3xl font-bold">Analytics</h1>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i} className="animate-pulse">
              <CardHeader>
                <div className="h-4 bg-muted rounded w-1/2" />
                <div className="h-8 bg-muted rounded w-3/4 mt-2" />
              </CardHeader>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Analytics</h1>
        <p className="text-muted-foreground mt-1">
          Track your progress and insights
        </p>
      </div>

      {/* Overall Stats */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Logs</CardTitle>
            <Calendar className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.totalLogs}</div>
            <p className="text-xs text-muted-foreground">
              {stats.totalCompleted} completed
            </p>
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
            <Progress value={stats.completionRate} className="mt-2" />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">
              Longest Streak
            </CardTitle>
            <Award className="h-4 w-4 text-yellow-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.maxStreak} days</div>
            <p className="text-xs text-muted-foreground">Best performance</p>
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
            <p className="text-xs text-muted-foreground">Currently active</p>
          </CardContent>
        </Card>
      </div>

      {/* Habit-wise Analytics */}
      <Tabs defaultValue="progress" className="space-y-4">
        <TabsList>
          <TabsTrigger value="progress">Progress Overview</TabsTrigger>
          <TabsTrigger value="rl">RL Insights</TabsTrigger>
        </TabsList>

        <TabsContent value="progress" className="space-y-4">
          {habits.length === 0 ? (
            <Card>
              <CardContent className="pt-6">
                <div className="text-center py-12">
                  <Target className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No habits yet</h3>
                  <p className="text-muted-foreground">
                    Create habits to see analytics
                  </p>
                </div>
              </CardContent>
            </Card>
          ) : (
            <div className="grid gap-4 md:grid-cols-2">
              {habits.map((habit) => {
                const progress = habitProgress.get(habit.id);
                if (!progress) return null;

                return (
                  <Card key={habit.id}>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Target className="w-5 h-5 text-primary" />
                        {habit.name}
                      </CardTitle>
                      <CardDescription>{habit.category}</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <div className="grid grid-cols-3 gap-4">
                        <div>
                          <div className="text-sm text-muted-foreground">
                            Current Streak
                          </div>
                          <div className="text-2xl font-bold flex items-center gap-1">
                            {progress.current_streak}
                            {progress.current_streak > 0 && (
                              <Flame className="w-5 h-5 text-orange-500" />
                            )}
                          </div>
                        </div>
                        <div>
                          <div className="text-sm text-muted-foreground">
                            Best Streak
                          </div>
                          <div className="text-2xl font-bold flex items-center gap-1">
                            {progress.longest_streak}
                            {progress.longest_streak > 0 && (
                              <Award className="w-5 h-5 text-yellow-500" />
                            )}
                          </div>
                        </div>
                        <div>
                          <div className="text-sm text-muted-foreground">
                            Total Done
                          </div>
                          <div className="text-2xl font-bold">
                            {habit.total_completions || 0}
                          </div>
                        </div>
                      </div>

                      <div>
                        <div className="flex justify-between text-sm mb-2">
                          <span className="text-muted-foreground">
                            Completion Rate
                          </span>
                          <span className="font-semibold">
                            {Math.round(progress.completion_rate)}%
                          </span>
                        </div>
                        <Progress value={progress.completion_rate} />
                      </div>

                      <div className="text-sm text-muted-foreground">
                        {progress.total_logs > 0
                          ? `${progress.completed_count} of ${progress.total_logs} logs completed`
                          : habit.total_completions > 0
                          ? `${habit.total_completions} total completions`
                          : "No logs yet"}
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          )}
        </TabsContent>

        <TabsContent value="rl" className="space-y-4">
          <Card className="bg-primary/5 border-primary/20">
            <CardContent className="pt-6">
              <div className="flex items-start gap-3">
                <TrendingUp className="w-5 h-5 text-primary mt-0.5" />
                <div>
                  <h3 className="font-semibold mb-1">
                    Reinforcement Learning Insights
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    Our RL agent learns from your behavior to provide
                    personalized motivation. These metrics show how the AI is
                    adapting to your habits.
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {habits.length === 0 ? (
            <Card>
              <CardContent className="pt-6">
                <div className="text-center py-12">
                  <Target className="w-16 h-16 mx-auto text-muted-foreground mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No data yet</h3>
                  <p className="text-muted-foreground">
                    RL insights will appear as you track your habits
                  </p>
                </div>
              </CardContent>
            </Card>
          ) : (
            <div className="grid gap-4 md:grid-cols-2">
              {habits.map((habit) => {
                const stats = rlStats.get(habit.id);
                if (!stats) return null;

                return (
                  <Card key={habit.id}>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Target className="w-5 h-5 text-primary" />
                        {stats.habit_name}
                      </CardTitle>
                      <CardDescription>RL Performance Metrics</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <div className="text-sm text-muted-foreground">
                            Interactions
                          </div>
                          <div className="text-2xl font-bold">
                            {stats.total_interactions}
                          </div>
                        </div>
                        <div>
                          <div className="text-sm text-muted-foreground">
                            Avg Reward
                          </div>
                          <div className="text-2xl font-bold">
                            {stats.average_reward.toFixed(2)}
                          </div>
                        </div>
                      </div>

                      {stats.best_action && (
                        <div>
                          <div className="text-sm text-muted-foreground mb-2">
                            Best Action
                          </div>
                          <Badge variant="default" className="text-sm">
                            {stats.best_action}
                          </Badge>
                        </div>
                      )}

                      {Object.keys(stats.action_performance).length > 0 && (
                        <div>
                          <div className="text-sm text-muted-foreground mb-2">
                            Action Performance
                          </div>
                          <div className="space-y-2">
                            {Object.entries(stats.action_performance).map(
                              ([action, perf]) => (
                                <div
                                  key={action}
                                  className="flex justify-between items-center text-sm"
                                >
                                  <span>{action}</span>
                                  <span className="text-muted-foreground">
                                    {perf.count} times,{" "}
                                    {perf.avg_reward.toFixed(2)} avg
                                  </span>
                                </div>
                              )
                            )}
                          </div>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}

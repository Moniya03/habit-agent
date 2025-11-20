import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { HabitDetail } from "@/types";
import { motion } from "framer-motion";
import { CheckCircle2, Circle, Flame, TrendingUp } from "lucide-react";
import { Link } from "react-router-dom";

interface HabitCardProps {
  habit: HabitDetail;
  onLogProgress?: (habitId: string) => void;
  isLoggedToday?: boolean;
  delay?: number;
}

export function HabitCard({
  habit,
  onLogProgress,
  isLoggedToday = false,
  delay = 0,
}: HabitCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3, delay }}
      whileHover={{ scale: 1.02 }}
    >
      <Card className="relative overflow-hidden">
        {habit.current_streak > 0 && (
          <motion.div
            className="absolute top-2 right-2"
            animate={{ rotate: [0, 10, -10, 0] }}
            transition={{ duration: 2, repeat: Infinity, repeatDelay: 3 }}
          >
            <Badge variant="secondary" className="gap-1">
              <Flame className="h-3 w-3 text-orange-500" />
              {habit.current_streak} day streak
            </Badge>
          </motion.div>
        )}
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <motion.div
              whileHover={{ scale: 1.2, rotate: 360 }}
              transition={{ duration: 0.3 }}
            >
              {isLoggedToday ? (
                <CheckCircle2 className="h-5 w-5 text-green-500" />
              ) : (
                <Circle className="h-5 w-5 text-muted-foreground" />
              )}
            </motion.div>
            <span className="line-clamp-1">{habit.name}</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {habit.goal && (
            <p className="text-sm text-muted-foreground line-clamp-2">
              {habit.goal}
            </p>
          )}

          <div className="flex items-center gap-4 text-sm">
            <div className="flex items-center gap-1">
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
              <span className="font-medium">
                {Math.round(habit.completion_rate)}%
              </span>
            </div>
            {habit.category && (
              <Badge variant="outline" className="capitalize">
                {habit.category}
              </Badge>
            )}
          </div>

          <div className="flex gap-2">
            {onLogProgress && !isLoggedToday && (
              <Button
                size="sm"
                onClick={() => onLogProgress(habit.id)}
                className="flex-1"
              >
                Log Today
              </Button>
            )}
            <Button size="sm" variant="outline" asChild className="flex-1">
              <Link to={`/progress?habit=${habit.id}`}>View Details</Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}

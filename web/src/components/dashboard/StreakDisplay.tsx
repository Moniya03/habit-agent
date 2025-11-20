import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { motion } from "framer-motion";
import { Flame } from "lucide-react";

interface StreakDisplayProps {
  currentStreak: number;
  longestStreak?: number;
  habitName?: string;
  delay?: number;
}

export function StreakDisplay({
  currentStreak,
  longestStreak,
  habitName,
  delay = 0,
}: StreakDisplayProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay }}
    >
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">
            {habitName ? `${habitName} Streak` : "Current Streak"}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-center">
            <motion.div
              animate={{
                scale: currentStreak > 0 ? [1, 1.1, 1] : 1,
                rotate: currentStreak > 0 ? [0, 5, -5, 0] : 0,
              }}
              transition={{
                duration: 2,
                repeat: currentStreak > 0 ? Infinity : 0,
                repeatDelay: 3,
              }}
            >
              <Flame
                className={`h-24 w-24 ${
                  currentStreak > 0
                    ? "text-orange-500"
                    : "text-muted-foreground"
                }`}
              />
            </motion.div>
          </div>

          <div className="text-center space-y-2">
            <motion.div
              className="text-5xl font-bold"
              key={currentStreak}
              initial={{ scale: 1.5, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ duration: 0.3 }}
            >
              {currentStreak}
            </motion.div>
            <p className="text-muted-foreground">
              {currentStreak === 1 ? "day" : "days"}
            </p>

            {longestStreak !== undefined && longestStreak > 0 && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.2 }}
                className="pt-4 border-t"
              >
                <p className="text-sm text-muted-foreground">
                  Personal Best:{" "}
                  <span className="font-semibold">{longestStreak}</span> days
                </p>
              </motion.div>
            )}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}

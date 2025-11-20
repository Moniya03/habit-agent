import { motion } from "framer-motion";

interface LoadingSkeletonProps {
  count?: number;
  type?: "card" | "stat" | "list";
}

export function LoadingSkeleton({
  count = 4,
  type = "card",
}: LoadingSkeletonProps) {
  if (type === "stat") {
    return (
      <>
        {Array.from({ length: count }).map((_, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: i * 0.1 }}
            className="rounded-lg border bg-card p-6 space-y-2"
          >
            <div className="h-4 bg-muted rounded w-1/2 animate-pulse" />
            <div className="h-8 bg-muted rounded w-3/4 animate-pulse" />
          </motion.div>
        ))}
      </>
    );
  }

  if (type === "list") {
    return (
      <div className="space-y-3">
        {Array.from({ length: count }).map((_, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.1 }}
            className="rounded-lg border bg-card p-4 space-y-2"
          >
            <div className="h-4 bg-muted rounded w-1/3 animate-pulse" />
            <div className="h-3 bg-muted rounded w-2/3 animate-pulse" />
          </motion.div>
        ))}
      </div>
    );
  }

  return (
    <>
      {Array.from({ length: count }).map((_, i) => (
        <motion.div
          key={i}
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: i * 0.1 }}
          className="rounded-lg border bg-card p-6 space-y-4"
        >
          <div className="flex items-center justify-between">
            <div className="h-5 bg-muted rounded w-1/2 animate-pulse" />
            <div className="h-4 w-4 bg-muted rounded-full animate-pulse" />
          </div>
          <div className="space-y-2">
            <div className="h-4 bg-muted rounded w-3/4 animate-pulse" />
            <div className="h-4 bg-muted rounded w-1/2 animate-pulse" />
          </div>
        </motion.div>
      ))}
    </>
  );
}

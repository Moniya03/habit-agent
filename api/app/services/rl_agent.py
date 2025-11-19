"""
UCB1 Contextual Bandit RL Agent for habit recommendations.

The agent selects actions based on the Upper Confidence Bound (UCB1) algorithm:
- Balances exploration (trying new actions) with exploitation (using best actions)
- Maintains running statistics for each (context, action) pair
- Updates beliefs after receiving delayed rewards

Actions:
- send_reminder: Simple friendly reminder
- send_tip: Practical advice from LLM
- send_quote: Motivational quote
- send_celebration: Congratulate on streaks
- send_reflection_question: Reflective prompt
- reduce_load: Lower habit goal temporarily
- switch_to_easy_variant: Suggest easier version
- stay_silent: No intervention
- show_dashboard_notification: Dashboard alert
- schedule_future_reminder: Plan future reminder
"""

import math
from typing import Dict, Tuple, Optional, Any
from datetime import datetime
from collections import defaultdict

from app.types.rl_context import RLContext
from app.models import RLStats, User, Habit
from app.utils.logger import setup_logger
from beanie import PydanticObjectId

logger = setup_logger(__name__)

# All possible actions
ALL_ACTIONS = [
    "send_reminder",
    "send_tip",
    "send_quote",
    "send_celebration",
    "send_reflection_question",
    "reduce_load",
    "switch_to_easy_variant",
    "stay_silent",
    "show_dashboard_notification",
    "schedule_future_reminder"
]


class ActionStats:
    """Statistics for a single (context, action) pair."""

    def __init__(self, mean_reward: float = 0.0, count: int = 0):
        self.mean_reward = mean_reward
        self.count = count

    def update(self, reward: float):
        """Update statistics with a new reward."""
        self.count += 1
        # Incremental mean update
        self.mean_reward += (reward - self.mean_reward) / self.count

    def get_ucb_score(self, total_count: int, exploration_param: float = 2.0) -> float:
        """
        Calculate UCB1 score.

        UCB1 = mean_reward + exploration_param * sqrt(ln(total_count) / count)

        Args:
            total_count: Total number of actions taken across all arms
            exploration_param: Controls exploration vs exploitation (higher = more exploration)

        Returns:
            UCB score for this action
        """
        if self.count == 0:
            return float('inf')  # Always try unexplored actions first

        exploitation = self.mean_reward
        exploration = exploration_param * math.sqrt(math.log(total_count) / self.count)

        return exploitation + exploration

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "mean_reward": self.mean_reward,
            "count": self.count
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ActionStats":
        """Create from dictionary."""
        return cls(
            mean_reward=data.get("mean_reward", 0.0),
            count=data.get("count", 0)
        )


class UCB1Agent:
    """
    UCB1 Contextual Bandit Agent.

    Maintains statistics for each (context, action) pair and selects actions
    using the UCB1 algorithm to balance exploration and exploitation.
    """

    def __init__(self, exploration_param: float = 2.0):
        """
        Initialize the RL agent.

        Args:
            exploration_param: Controls exploration vs exploitation
        """
        self.exploration_param = exploration_param

        # In-memory statistics: {(context_key, action): ActionStats}
        self.stats: Dict[Tuple[str, str], ActionStats] = defaultdict(ActionStats)

        # Total action count per context
        self.context_counts: Dict[str, int] = defaultdict(int)

        logger.info(f"UCB1Agent initialized with exploration_param={exploration_param}")

    def _context_to_key(self, context: RLContext) -> str:
        """
        Convert RLContext to a hashable key.

        For simplicity, we discretize the context into bins.
        More sophisticated approaches could use function approximation.
        """
        # Discretize streak into bins
        if context.streak == 0:
            streak_bin = "0"
        elif context.streak <= 3:
            streak_bin = "1-3"
        elif context.streak <= 7:
            streak_bin = "4-7"
        elif context.streak <= 30:
            streak_bin = "8-30"
        else:
            streak_bin = "30+"

        return f"{context.habit_name}|{context.sentiment}|{context.intent}|{context.time_of_day}|{streak_bin}"

    def _get_context_appropriate_actions(self, context: RLContext) -> list[str]:
        """
        Filter actions based on context to make them more relevant.
        This helps the agent learn faster by restricting inappropriate actions.
        """
        # Always include these as baseline options
        base_actions = ["send_reminder", "send_tip", "stay_silent"]

        # Context-specific actions
        additional = []

        # High streak → celebrate!
        if context.streak >= 7:
            additional.extend(["send_celebration", "send_quote"])

        # Frustrated/negative → support
        if context.sentiment in ["frustrated", "negative"]:
            additional.extend(["send_tip", "reduce_load", "switch_to_easy_variant"])

        # Motivated/positive → encourage
        if context.sentiment in ["motivated", "positive"]:
            additional.extend(["send_celebration", "send_quote"])

        # Seeking help → actionable advice
        if context.intent == "seek_help":
            additional.extend(["send_tip", "send_reflection_question", "reduce_load"])

        # Check-in → gentle nudge
        if context.intent == "check_in":
            additional.extend(["send_quote", "show_dashboard_notification"])

        # Morning → reminders
        if context.time_of_day == "morning":
            additional.extend(["schedule_future_reminder"])

        # Combine and deduplicate
        return list(set(base_actions + additional))

    def select_action(self, context: RLContext) -> str:
        """
        Select the best action for the given context using UCB1 + epsilon-greedy.

        Args:
            context: The current RL context

        Returns:
            Selected action name
        """
        import random

        context_key = self._context_to_key(context)
        total_count = self.context_counts.get(context_key, 0)

        # Get context-appropriate actions (or all if we want full exploration)
        # Use all actions for maximum diversity
        candidate_actions = ALL_ACTIONS

        # Calculate UCB scores for candidate actions
        best_action = None
        best_score = float('-inf')
        action_scores = []

        for action in candidate_actions:
            key = (context_key, action)
            stats = self.stats.get(key, ActionStats())
            score = stats.get_ucb_score(total_count, self.exploration_param)

            action_scores.append((action, score, stats.count, stats.mean_reward))

            if score > best_score:
                best_score = score
                best_action = action

        # Log all scores for debugging
        logger.debug(f"Context '{context_key}' (total_count={total_count}):")
        for action, score, count, mean in action_scores[:5]:  # Top 5
            logger.debug(f"  {action}: ucb={score:.3f}, count={count}, mean={mean:.3f}")

        # Epsilon-greedy: 30% of the time, pick a random unexplored action
        unexplored = [a for a in candidate_actions if self.stats.get((context_key, a), ActionStats()).count == 0]
        if unexplored and random.random() < 0.3:
            best_action = random.choice(unexplored)
            logger.info(f"🎲 Exploring new action: '{best_action}' ({len(unexplored)} unexplored)")
        else:
            logger.info(f"✓ Selected action '{best_action}' for context '{context_key}' (ucb={best_score:.3f})")

        return best_action or ALL_ACTIONS[0]

    def update(self, context: RLContext, action: str, reward: float):
        """
        Update the agent's beliefs after receiving a reward.

        Args:
            context: The context when action was taken
            action: The action that was taken
            reward: The reward received (0.0 to 1.0)
        """
        context_key = self._context_to_key(context)
        key = (context_key, action)

        # Update statistics
        stats = self.stats.get(key, ActionStats())
        stats.update(reward)
        self.stats[key] = stats

        # Increment context count
        self.context_counts[context_key] += 1

        logger.info(
            f"Updated agent: context='{context_key}', action='{action}', "
            f"reward={reward:.2f}, new_mean={stats.mean_reward:.3f}, count={stats.count}"
        )

    async def load_from_db(self, user_id: PydanticObjectId, habit_id: PydanticObjectId):
        """
        Load statistics from RLStats collection for bootstrapping.

        Args:
            user_id: User ID
            habit_id: Habit ID
        """
        rl_stat = await RLStats.find_one(
            RLStats.user.ref.id == user_id,
            RLStats.habit.ref.id == habit_id
        )

        if not rl_stat:
            logger.info(f"No existing stats found for user {user_id}, habit {habit_id}")
            return

        # Load action stats
        for action, data in rl_stat.action_stats.items():
            # We need to reconstruct context keys - this is a simplified version
            # In production, you might store full context keys or use habit-level aggregates
            stats = ActionStats.from_dict(data)
            # Store with a generic context key (this is a simplification)
            generic_key = f"{rl_stat.habit}|neutral|check_in|unknown|0"
            self.stats[(generic_key, action)] = stats

        logger.info(f"Loaded {len(rl_stat.action_stats)} action stats from DB")

    async def save_to_db(
        self,
        user_id: PydanticObjectId,
        habit_id: PydanticObjectId,
        habit_name: str
    ):
        """
        Save aggregated statistics to RLStats collection.

        Args:
            user_id: User ID
            habit_id: Habit ID
            habit_name: Habit name
        """
        # Aggregate stats per action across all contexts
        action_aggregates: Dict[str, Dict[str, Any]] = {}

        for (context_key, action), stats in self.stats.items():
            # Only aggregate for this specific habit
            if not context_key.startswith(habit_name):
                continue

            if action not in action_aggregates:
                action_aggregates[action] = {
                    "mean_reward": 0.0,
                    "count": 0,
                    "total_reward": 0.0
                }

            agg = action_aggregates[action]
            agg["count"] += stats.count
            agg["total_reward"] += stats.mean_reward * stats.count

        # Calculate final aggregated means
        for action, agg in action_aggregates.items():
            if agg["count"] > 0:
                agg["mean_reward"] = agg["total_reward"] / agg["count"]

        # Find best action
        best_action = None
        best_reward = -1.0
        total_interactions = 0
        total_reward_sum = 0.0

        for action, agg in action_aggregates.items():
            total_interactions += agg["count"]
            total_reward_sum += agg["total_reward"]

            if agg["mean_reward"] > best_reward:
                best_reward = agg["mean_reward"]
                best_action = action

        average_reward = total_reward_sum / total_interactions if total_interactions > 0 else 0.0

        # Update or create RLStats document
        rl_stat = await RLStats.find_one(
            RLStats.user.ref.id == user_id,
            RLStats.habit.ref.id == habit_id
        )

        if rl_stat:
            # Update existing
            rl_stat.total_interactions = total_interactions
            rl_stat.average_reward = average_reward
            rl_stat.best_action = best_action
            rl_stat.action_stats = action_aggregates
            rl_stat.updated_at = datetime.utcnow()
            await rl_stat.save()
        else:
            # Create new
            user = await User.get(user_id)
            habit = await Habit.get(habit_id)

            if not user or not habit:
                logger.error(f"User or Habit not found: user={user_id}, habit={habit_id}")
                return

            from beanie import Link
            rl_stat = RLStats(
                user=Link(user, User),  # type: ignore
                habit=Link(habit, Habit),  # type: ignore
                total_interactions=total_interactions,
                average_reward=average_reward,
                best_action=best_action,
                action_stats=action_aggregates,
                updated_at=datetime.utcnow()
            )
            await rl_stat.insert()

        logger.info(
            f"Saved RL stats to DB: total={total_interactions}, "
            f"avg_reward={average_reward:.3f}, best_action={best_action}"
        )

    def get_stats_summary(self, context: RLContext) -> Dict[str, Any]:
        """
        Get a summary of statistics for a given context.

        Args:
            context: The context to get stats for

        Returns:
            Dictionary with action statistics and UCB scores
        """
        context_key = self._context_to_key(context)
        total_count = self.context_counts.get(context_key, 0)

        summary = {}
        for action in ALL_ACTIONS:
            key = (context_key, action)
            stats = self.stats.get(key, ActionStats())
            ucb_score = stats.get_ucb_score(total_count, self.exploration_param) if total_count > 0 else 0.0

            summary[action] = {
                "mean_reward": stats.mean_reward,
                "count": stats.count,
                "ucb_score": ucb_score if ucb_score != float('inf') else 999.0
            }

        return summary


# Global singleton instance
_agent: Optional[UCB1Agent] = None


def get_rl_agent() -> UCB1Agent:
    """Get or create the global RL agent instance."""
    global _agent
    if _agent is None:
        _agent = UCB1Agent(exploration_param=3.0)  # Higher = more exploration
    return _agent


def reset_rl_agent():
    """Reset the global RL agent (useful for testing)."""
    global _agent
    _agent = None

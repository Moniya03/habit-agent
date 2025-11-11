# Services Documentation

This directory contains service layer implementations for all Beanie models. Each service provides comprehensive CRUD operations and domain-specific methods.

## Service Files

- `user_service.py` - User management operations
- `habit_service.py` - Habit tracking operations
- `interaction_service.py` - RL interaction logging
- `progress_log_service.py` - Progress tracking operations
- `rl_stats_service.py` - Reinforcement learning statistics

## Common Patterns

All services follow these patterns:

### Import and Usage

```python
from app.services import UserService, HabitService

# Create a user
user = await UserService.create(username="john_doe", email="john@example.com")

# Get user by ID
user = await UserService.get_by_id(user_id)

# Update user
updated_user = await UserService.update(user_id, email="newemail@example.com")

# Delete user
deleted = await UserService.delete(user_id)
```

### Beanie Built-in Methods Used

Each service leverages Beanie's powerful ODM features:

- **`insert()`** - Insert new document into database
- **`save()`** - Save/update existing document
- **`get(id)`** - Get document by ObjectId
- **`find()`** - Query documents with filters
- **`find_one()`** - Get single document matching criteria
- **`find_all()`** - Get all documents
- **`count()`** - Count documents matching criteria
- **`delete()`** - Delete document from database
- **`to_list()`** - Convert query results to list
- **`skip()` / `limit()`** - Pagination support
- **`sort()`** - Sort results (use `-field` for descending)
- **`first_or_none()`** - Get first result or None
- **`fetch_links=True`** - Fetch linked documents

### Logging

All services use the logger from `app.utils.logger`:

```python
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
```

Log levels used:
- `logger.info()` - Successful operations (create, update, delete)
- `logger.debug()` - Retrieval operations and counts
- `logger.warning()` - Not found scenarios
- `logger.error()` - Exceptions with full traceback

## Service Details

### UserService

**Methods:**
- `create(username, email)` - Create new user
- `get_by_id(user_id)` - Get user by ID
- `get_by_username(username)` - Get user by username
- `get_by_email(email)` - Get user by email
- `get_all(skip, limit)` - Get all users with pagination
- `update(user_id, **kwargs)` - Update user fields
- `delete(user_id)` - Delete user
- `count()` - Count total users

### HabitService

**Methods:**
- `create(user_id, name, goal, time_preference, category, is_active)` - Create habit
- `get_by_id(habit_id, fetch_links)` - Get habit by ID
- `get_by_user(user_id, is_active, skip, limit)` - Get user's habits
- `get_by_category(category, skip, limit)` - Get habits by category
- `get_all(skip, limit)` - Get all habits
- `update(habit_id, **kwargs)` - Update habit
- `activate(habit_id)` - Activate a habit
- `deactivate(habit_id)` - Deactivate a habit
- `delete(habit_id)` - Delete habit
- `count(user_id)` - Count habits

### InteractionService

**Methods:**
- `create(user_id, habit_id, context, action, reward)` - Create interaction
- `get_by_id(interaction_id, fetch_links)` - Get interaction by ID
- `get_by_user(user_id, skip, limit)` - Get user's interactions
- `get_by_habit(habit_id, skip, limit)` - Get habit's interactions
- `get_by_user_and_habit(user_id, habit_id, skip, limit)` - Get specific interactions
- `get_by_action(action, skip, limit)` - Get interactions by action type
- `get_recent(user_id, habit_id, days, skip, limit)` - Get recent interactions
- `get_all(skip, limit)` - Get all interactions
- `delete(interaction_id)` - Delete interaction
- `count(user_id, habit_id)` - Count interactions
- `calculate_average_reward(user_id, habit_id)` - Calculate avg reward

### ProgressLogService

**Methods:**
- `create(user_id, habit_id, completed, log_date, streak, sentiment, notes)` - Create log
- `get_by_id(log_id, fetch_links)` - Get log by ID
- `get_by_user(user_id, skip, limit)` - Get user's logs
- `get_by_habit(habit_id, skip, limit)` - Get habit's logs
- `get_by_user_and_habit(user_id, habit_id, skip, limit)` - Get specific logs
- `get_by_date_range(start_date, end_date, user_id, habit_id, skip, limit)` - Get logs in date range
- `get_by_completion_status(completed, user_id, habit_id, skip, limit)` - Filter by status
- `get_recent(user_id, habit_id, days, skip, limit)` - Get recent logs
- `update(log_id, **kwargs)` - Update log
- `delete(log_id)` - Delete log
- `count(user_id, habit_id, completed)` - Count logs
- `get_current_streak(user_id, habit_id)` - Get current streak
- `calculate_completion_rate(user_id, habit_id, days)` - Calculate completion %

### RLStatsService

**Methods:**
- `create(user_id, habit_id, total_interactions, average_reward, best_action)` - Create stats
- `get_by_id(stats_id, fetch_links)` - Get stats by ID
- `get_by_user(user_id, skip, limit)` - Get user's stats
- `get_by_habit(habit_id, skip, limit)` - Get habit's stats
- `get_by_user_and_habit(user_id, habit_id)` - Get specific stats
- `get_all(skip, limit)` - Get all stats
- `update(stats_id, **kwargs)` - Update stats
- `update_by_user_and_habit(user_id, habit_id, ...)` - Update specific stats
- `increment_interactions(user_id, habit_id, count)` - Increment interaction count
- `upsert(user_id, habit_id, ...)` - Create or update stats
- `delete(stats_id)` - Delete stats
- `delete_by_user_and_habit(user_id, habit_id)` - Delete specific stats
- `count(user_id, habit_id)` - Count stats
- `get_top_performers(limit)` - Get top performing stats by reward

## Error Handling

All services:
- Validate that referenced documents exist before creating relationships
- Return `None` for not found scenarios (instead of raising exceptions)
- Return `False` for failed deletions (not found)
- Raise exceptions for actual errors (with logging)
- Use `exc_info=True` in error logging for full tracebacks

## Example Usage

```python
from app.services import (
    UserService,
    HabitService,
    ProgressLogService,
    InteractionService,
    RLStatsService
)
from app.types.rl_context import RLContext
from datetime import date

# Create a user
user = await UserService.create(username="alice", email="alice@example.com")

# Create a habit for the user
habit = await HabitService.create(
    user_id=user.id,
    name="Morning Exercise",
    goal="5 days per week",
    time_preference="morning",
    category="health"
)

# Log progress
log = await ProgressLogService.create(
    user_id=user.id,
    habit_id=habit.id,
    completed=True,
    log_date=date.today(),
    streak=5,
    sentiment="motivated",
    notes="Great workout today!"
)

# Create an interaction
context = RLContext(
    time_of_day="morning",
    day_of_week="Monday",
    streak=5,
    recent_completion_rate=0.8
)

interaction = await InteractionService.create(
    user_id=user.id,
    habit_id=habit.id,
    context=context,
    action="send_reminder",
    reward=1.0
)

# Update or create RL stats
stats = await RLStatsService.upsert(
    user_id=user.id,
    habit_id=habit.id,
    total_interactions=10,
    average_reward=0.75,
    best_action="send_reminder"
)

# Get recent progress
recent_logs = await ProgressLogService.get_recent(
    user_id=user.id,
    habit_id=habit.id,
    days=7
)

# Calculate completion rate
rate = await ProgressLogService.calculate_completion_rate(
    user_id=user.id,
    habit_id=habit.id,
    days=30
)

print(f"Completion rate: {rate:.2f}%")
```

## Type Checking Notes

You may see Pylance warnings about:
- Assigning `User`/`Habit` to `Link[User]`/`Link[Habit]` - Beanie handles this automatically
- Accessing `.id` on Link fields - This is a valid Beanie pattern
- Using `-` operator for sorting - This is MongoDB-style descending sort

These are all valid patterns that work correctly at runtime.

"""
Main workflow definition for the Habit RL Agent.

This creates a clean, linear graph with conditional edges for error handling.

Graph Flow:
1. parse_context → Parse user message into RLContext
2. fetch_data → Get habit data and streak from DB
3. select_action → RL agent selects best action
4. execute_action → Generate response message
5. store_interaction → Save interaction to DB
"""

from langgraph.graph import StateGraph, END

from app.langraph.state import RLAgentState
from app.langraph.graph.nodes import (
    parse_context_node,
    fetch_data_node,
    select_action_node,
    execute_action_node,
    store_interaction_node,
    should_continue,
)
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class HabitRLGraph:
    """
    LangGraph workflow for Habit RL Agent.

    Orchestrates the flow from user message → RL action → response.
    """

    def __init__(self):
        """Initialize and compile the graph."""
        self.graph = self._build_graph()
        logger.info("HabitRLGraph initialized successfully")

    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow.

        Returns:
            Compiled StateGraph
        """
        # Create graph
        workflow = StateGraph(RLAgentState)

        # Add nodes
        workflow.add_node("parse_context", parse_context_node)
        workflow.add_node("fetch_data", fetch_data_node)
        workflow.add_node("select_action", select_action_node)
        workflow.add_node("execute_action", execute_action_node)
        workflow.add_node("store_interaction", store_interaction_node)

        # Set entry point
        workflow.set_entry_point("parse_context")

        # Define edges with conditional routing
        workflow.add_conditional_edges(
            "parse_context",
            should_continue,
            {
                "continue": "fetch_data",
                "error": END
            }
        )

        workflow.add_conditional_edges(
            "fetch_data",
            should_continue,
            {
                "continue": "select_action",
                "error": END
            }
        )

        workflow.add_conditional_edges(
            "select_action",
            should_continue,
            {
                "continue": "execute_action",
                "error": END
            }
        )

        workflow.add_conditional_edges(
            "execute_action",
            should_continue,
            {
                "continue": "store_interaction",
                "error": END
            }
        )

        # Final node goes to END
        workflow.add_edge("store_interaction", END)

        # Compile and return
        return workflow.compile()

    async def run(
        self,
        user_id: str,
        habit_id: str,
        message: str
    ) -> RLAgentState:
        """
        Run the graph workflow.

        Args:
            user_id: User ID
            habit_id: Habit ID
            message: User's message

        Returns:
            Final state with results
        """
        logger.info(
            f"Running HabitRLGraph: user={user_id}, habit={habit_id}, "
            f"message='{message[:50]}...'"
        )

        # Initial state
        initial_state: RLAgentState = {
            "user_id": user_id,
            "habit_id": habit_id,
            "message": message,
            "current_streak": 0,
            "metadata": {}
        }

        # Execute graph
        try:
            final_state = await self.graph.ainvoke(initial_state)

            if final_state.get("error"):
                logger.error(f"Graph execution failed: {final_state['error']}")
            else:
                logger.info(
                    f"Graph execution successful. Action: {final_state.get('selected_action')}, "
                    f"Interaction: {final_state.get('interaction_id')}"
                )

            return final_state

        except Exception as e:
            logger.error(f"Error running graph: {e}", exc_info=True)
            return {
                **initial_state,
                "error": f"Graph execution failed: {str(e)}"
            }


# Singleton instance
_graph_instance = None


def get_habit_rl_graph() -> HabitRLGraph:
    """
    Get singleton instance of HabitRLGraph.

    Returns:
        HabitRLGraph instance
    """
    global _graph_instance
    if _graph_instance is None:
        _graph_instance = HabitRLGraph()
    return _graph_instance

import unittest
from unittest.mock import patch

from agent.execution_graph import execute_node, run_execution


class ExecutionGraphTests(unittest.TestCase):

    @patch("agent.execution_graph.initialize_database")
    @patch("agent.execution_graph.log_task")
    @patch("agent.execution_graph.execute_task")
    def test_execute_node_passes_mode_and_appends_result(
        self,
        execute_task,
        log_task,
        initialize_database
    ):

        task = {"action": "open"}
        existing_result = {"status": "previous"}
        execute_task.return_value = {"status": "launched"}

        result = execute_node({
            "current_index": 0,
            "plan": {"tasks": [task]},
            "approved": True,
            "mode": "android",
            "results": [existing_result]
        })

        execute_task.assert_called_once_with(
            task,
            approved=True,
            mode="android"
        )
        initialize_database.assert_called_once_with()
        log_task.assert_called_once_with(
            application="unknown",
            action="open",
            status="launched"
        )
        self.assertEqual(
            result,
            {
                "results": [
                    existing_result,
                    {
                        "status": "launched",
                        "task_number": 1
                    }
                ],
                "current_index": 1,
                "status": "processing"
            }
        )


    @patch("agent.execution_graph.initialize_database")
    @patch("agent.execution_graph.log_task")
    @patch("agent.execution_graph.execute_task")
    def test_execute_node_returns_exception_message(
        self,
        execute_task,
        log_task,
        initialize_database
    ):

        execute_task.side_effect = RuntimeError("device unavailable")

        result = execute_node({
            "current_index": 0,
            "plan": {"tasks": [{"action": "open"}]}
        })

        self.assertEqual(
            result["results"][0]["message"],
            "device unavailable"
        )

    @patch("agent.execution_graph.initialize_database")
    @patch(
        "agent.execution_graph.log_task",
        side_effect=RuntimeError("database unavailable")
    )
    @patch("agent.execution_graph.execute_task")
    def test_logging_failure_preserves_action_result(
        self,
        execute_task,
        log_task,
        initialize_database
    ):

        execute_task.return_value = {"status": "launched"}

        result = execute_node({
            "current_index": 0,
            "plan": {
                "tasks": [{
                    "application": "youtube",
                    "action": "open"
                }]
            }
        })

        execute_task.assert_called_once()
        self.assertEqual(
            result["results"][0]["status"],
            "launched"
        )
        self.assertEqual(
            result["results"][0]["logging_error"],
            "RuntimeError: database unavailable"
        )


    @patch("agent.execution_graph.execution_graph.invoke")
    def test_run_execution_passes_mode_to_graph_state(self, invoke):

        plan = {"tasks": []}

        run_execution(
            plan,
            approved=True,
            mode="android"
        )

        invoke.assert_called_once_with(
            {
                "plan": plan,
                "approved": True,
                "mode": "android"
            },
            config={"recursion_limit": 30}
        )


if __name__ == "__main__":

    unittest.main()

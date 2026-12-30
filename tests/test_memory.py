import unittest

from pathlib import Path

from tempfile import TemporaryDirectory

from unittest.mock import patch

from memory.database import initialize_database

from memory.preferences import (

    save_preference,

    get_preference,

    delete_preference
)

from memory.history import (

    save_message,

    get_history,

    search_history,

    log_task,

    get_task_history,

    clear_all_memory
)


class TestMemory(unittest.TestCase):

    def setUp(self):

        self.temp = TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)

        path = Path(self.temp.name) / "test.db"

        self.patcher = patch(

            "memory.database.DB_PATH",

            path
        )

        self.patcher.start()

        self.addCleanup(
            self.patcher.stop
        )

        initialize_database()


    def test_save_preference(self):

        save_preference(

            "language",

            "Telugu",

            approved=True
        )

        self.assertEqual(

            get_preference("language"),

            "Telugu"
        )


    def test_no_approval(self):

        result = save_preference(

            "language",

            "Hindi"
        )

        self.assertEqual(

            result["status"],

            "approval_required"
        )

        self.assertIsNone(

            get_preference("language")
        )


    def test_update_preference(self):

        save_preference(

            "language",

            "English",

            approved=True
        )

        save_preference(

            "language",

            "Telugu",

            approved=True
        )

        self.assertEqual(

            get_preference("language"),

            "Telugu"
        )


    def test_delete_preference(self):

        save_preference(

            "language",

            "Telugu",

            approved=True
        )

        delete_preference("language")

        self.assertIsNone(

            get_preference("language")
        )


    def test_conversation_history(self):

        save_message(

            "user",

            "Hello OmniAgent"
        )

        self.assertEqual(

            len(get_history()),

            1
        )


    def test_search_history(self):

        save_message(

            "user",

            "Search Python tutorials"
        )

        results = search_history("Python")

        self.assertEqual(

            len(results),

            1
        )


    def test_task_history(self):

        log_task(

            "youtube",

            "open",

            "launch_requested"
        )

        tasks = get_task_history()

        self.assertEqual(

            tasks[0]["application"],

            "youtube"
        )


    def test_clear_memory(self):

        save_message(

            "user",

            "Test message"
        )

        clear_all_memory()

        self.assertEqual(

            get_history(),

            []
        )


if __name__ == "__main__":

    unittest.main()
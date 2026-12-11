"""Unit tests for LARVA's SQLite memory store.

Run from the repository root with:
    python -m unittest discover -s tests -v
"""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import memory


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "memory.db"
        # Isolate tests from the user's real persistent memory database.
        self.path_patch = patch.object(memory, "_database_path", return_value=self.db_path)
        self.path_patch.start()
        memory.init_db()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_save_and_list_memory(self):
        memory_id = memory.save_memory("  Build LARVA  ", "project")
        rows = memory.list_memories()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], memory_id)
        self.assertEqual(rows[0]["content"], "Build LARVA")
        self.assertEqual(rows[0]["category"], "project")
        self.assertIn("created_at", rows[0])

    def test_duplicate_content_is_case_insensitive_and_returns_existing_id(self):
        first_id = memory.save_memory("Remember this")
        second_id = memory.save_memory("REMEMBER THIS", "other")
        self.assertEqual(first_id, second_id)
        self.assertEqual(len(memory.list_memories()), 1)

    def test_search_is_case_insensitive_and_substring_based(self):
        memory.save_memory("Flutter prototype")
        memory.save_memory("Local Python agent")
        results = memory.search_memories("FLUT")
        self.assertEqual([row["content"] for row in results], ["Flutter prototype"])

    def test_blank_search_lists_recent_memories(self):
        memory.save_memory("one")
        memory.save_memory("two")
        self.assertEqual(len(memory.search_memories("   ")), 2)

    def test_limit_is_applied(self):
        for item in ("one", "two", "three"):
            memory.save_memory(item)
        self.assertEqual(len(memory.list_memories(limit=2)), 2)
        self.assertEqual(len(memory.search_memories("", limit=1)), 1)

    def test_delete_returns_true_then_false(self):
        memory_id = memory.save_memory("remove me")
        self.assertTrue(memory.delete_memory(memory_id))
        self.assertFalse(memory.delete_memory(memory_id))
        self.assertEqual(memory.list_memories(), [])

    def test_invalid_content_and_category_are_rejected(self):
        for content in ("", "   "):
            with self.subTest(content=content), self.assertRaises(ValueError):
                memory.save_memory(content)
        with self.assertRaises(TypeError):
            memory.save_memory(None)
        with self.assertRaises(ValueError):
            memory.save_memory("valid", "  ")
        with self.assertRaises(TypeError):
            memory.save_memory("valid", None)

    def test_invalid_limits_are_rejected(self):
        for limit in (0, -1):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                memory.list_memories(limit)
        for limit in (True, 1.5, "2"):
            with self.subTest(limit=limit), self.assertRaises(TypeError):
                memory.search_memories(limit=limit)

    def test_invalid_search_query_and_memory_id_are_rejected(self):
        with self.assertRaises(TypeError):
            memory.search_memories(None)
        for memory_id in (0, -1):
            with self.subTest(memory_id=memory_id), self.assertRaises(ValueError):
                memory.delete_memory(memory_id)
        for memory_id in (True, "1", 1.2):
            with self.subTest(memory_id=memory_id), self.assertRaises(TypeError):
                memory.delete_memory(memory_id)


if __name__ == "__main__":
    unittest.main()

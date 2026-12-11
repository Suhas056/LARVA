"""Focused unit tests for LARVA's agent-facing memory tools.

External voice, model, and search packages are stubbed so these tests stay
fast and deterministic in CI without microphone, network, or Ollama access.
"""
import importlib
import json
import sys
import types
import unittest
from unittest.mock import Mock
from unittest.mock import patch

import memory


def _stub_module(name, **attributes):
    module = types.ModuleType(name)
    for key, value in attributes.items():
        setattr(module, key, value)
    return module


class AgentMemoryToolTests(unittest.TestCase):
    def setUp(self):
        self.module_stubs = {
            "ollama": _stub_module("ollama", chat=lambda **kwargs: None),
            "speech_output": _stub_module("speech_output", speak=lambda text: None),
            "voice": _stub_module(
                "voice",
                listen_for_command=lambda: None,
                wait_for_wake_word=lambda: False,
            ),
            "web_search": _stub_module("web_search", search_web=lambda query: "{}"),
        }
        with patch.dict(sys.modules, self.module_stubs):
            sys.modules.pop("agent", None)
            self.agent = importlib.import_module("agent")
        self.agent.chat_history[:] = [self.agent.chat_history[0]]

    def tearDown(self):
        sys.modules.pop("agent", None)

    def test_tool_registry_and_function_map_are_consistent(self):
        registered_names = {tool.__name__ for tool in self.agent.tools}
        # The search stub is a lambda, so its Python __name__ differs from
        # the registered tool key; validate it separately.
        self.assertEqual(
            registered_names - {"<lambda>"},
            set(self.agent.available_functions) - {"search_web"},
        )
        self.assertIn("search_web", self.agent.available_functions)
        self.assertTrue({
            "remember_fact",
            "search_memory",
            "list_saved_memories",
            "forget_memory",
        }.issubset(registered_names))

    def test_remember_fact_returns_json_confirmation(self):
        with patch.object(memory, "save_memory", return_value=42) as save:
            result = json.loads(self.agent.remember_fact("Keep this", "personal"))
        save.assert_called_once_with("Keep this", "personal")
        self.assertEqual(result, {"ok": True, "message": "Memory saved.", "id": 42})

    def test_remember_fact_reports_storage_failure(self):
        with patch.object(memory, "save_memory", side_effect=OSError("disk error")):
            result = json.loads(self.agent.remember_fact("Keep this"))
        self.assertFalse(result["ok"])
        self.assertIn("disk error", result["error"])

    def test_search_and_list_return_memory_payloads(self):
        expected = [{"id": 3, "content": "Java", "category": "study"}]
        with patch.object(memory, "search_memories", return_value=expected) as search:
            result = json.loads(self.agent.search_memory("java", 2))
        search.assert_called_once_with("java", 2)
        self.assertEqual(result, {"ok": True, "memories": expected})

        with patch.object(memory, "list_memories", return_value=expected) as listing:
            result = json.loads(self.agent.list_saved_memories(4))
        listing.assert_called_once_with(4)
        self.assertEqual(result, {"ok": True, "memories": expected})

    def test_forget_memory_reports_deleted_and_missing_ids(self):
        with patch.object(memory, "delete_memory", return_value=True):
            self.assertEqual(
                json.loads(self.agent.forget_memory(7)),
                {"ok": True, "message": "Memory deleted.", "id": 7},
            )
        with patch.object(memory, "delete_memory", return_value=False):
            self.assertEqual(
                json.loads(self.agent.forget_memory(8)),
                {
                    "ok": True,
                    "message": "Memory not found; nothing was deleted.",
                    "id": 8,
                },
            )


if __name__ == "__main__":
    unittest.main()

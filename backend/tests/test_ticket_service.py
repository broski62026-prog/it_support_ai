import unittest
from types import SimpleNamespace

from app.services.ticket_service import (
    create_ticket_preview,
    find_unresolved_message_pair,
)


class CreateTicketPreviewTests(unittest.TestCase):
    def test_collapses_whitespace_and_keeps_short_descriptions_intact(self):
        self.assertEqual(
            create_ticket_preview("Printer\n  is offline"),
            "Printer is offline",
        )

    def test_truncates_long_descriptions_with_an_ellipsis(self):
        preview = create_ticket_preview("A" * 200)

        self.assertEqual(len(preview), 140)
        self.assertTrue(preview.endswith("..."))


class FindUnresolvedMessagePairTests(unittest.TestCase):
    def test_returns_only_the_matching_query_and_its_adjacent_response(self):
        messages = [
            SimpleNamespace(sender="user", content="Earlier question"),
            SimpleNamespace(sender="assistant", content="Earlier answer"),
            SimpleNamespace(sender="user", content="Unresolved question"),
            SimpleNamespace(sender="assistant", content="Matching answer"),
            SimpleNamespace(sender="user", content="Later question"),
            SimpleNamespace(sender="assistant", content="Later answer"),
        ]

        pair = find_unresolved_message_pair(messages, "Unresolved question")

        self.assertEqual(
            (pair[0].content, pair[1].content),
            ("Unresolved question", "Matching answer"),
        )

    def test_does_not_match_an_answer_after_an_unrelated_user_message(self):
        messages = [
            SimpleNamespace(sender="user", content="Unresolved question"),
            SimpleNamespace(sender="user", content="Different question"),
            SimpleNamespace(sender="assistant", content="Different answer"),
        ]

        self.assertIsNone(
            find_unresolved_message_pair(messages, "Unresolved question")
        )

    def test_selects_latest_pair_when_the_same_query_appears_more_than_once(self):
        messages = [
            SimpleNamespace(sender="user", content="Unresolved question"),
            SimpleNamespace(sender="assistant", content="First answer"),
            SimpleNamespace(sender="user", content="Unresolved question"),
            SimpleNamespace(sender="assistant", content="Ticket-triggering answer"),
        ]

        pair = find_unresolved_message_pair(messages, "Unresolved question")

        self.assertEqual(pair[1].content, "Ticket-triggering answer")


if __name__ == "__main__":
    unittest.main()

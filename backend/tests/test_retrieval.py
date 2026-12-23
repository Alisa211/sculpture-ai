"""Offline retrieval tests with deterministic fake dependencies."""
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock

from app.services.rag_service import RAGService


class RetrievalTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.embed = AsyncMock(return_value=[0.25, 0.75])
        self.repo = SimpleNamespace(
            find_similar_sculptures=AsyncMock(return_value=[]),
            find_ancient_texts=AsyncMock(return_value=[]),
        )
        self.service = RAGService(
            None,
            embeddings_client=SimpleNamespace(generate_embedding=self.embed),
            kb_repo=self.repo,
        )

    async def test_empty_results_and_requested_limit(self):
        self.assertEqual(await self.service.search_sculptures("bronze", limit=2), [])
        self.embed.assert_awaited_once_with("bronze")
        self.repo.find_similar_sculptures.assert_awaited_once_with([0.25, 0.75], limit=2)

    async def test_sculpture_fields(self):
        row = dict(id=1, title="Study", period="Modern", region="India",
                   material="stone", summary="A study in balance")
        self.repo.find_similar_sculptures.return_value = [SimpleNamespace(**row)]
        self.assertEqual(await self.service.search_sculptures("study"), [row])

    async def test_texts_preserve_repository_order(self):
        self.repo.find_ancient_texts.return_value = [
            SimpleNamespace(text="First"), SimpleNamespace(text="Second")
        ]
        self.assertEqual(await self.service.search_ancient_texts("rules"), ["First", "Second"])
        self.repo.find_ancient_texts.assert_awaited_once_with([0.25, 0.75], limit=3)

    async def test_vision_without_optional_style_traits(self):
        vision = SimpleNamespace(iconography=["lotus"], motifs=[], deity=None,
                                 tradition=None, region="India")
        self.assertEqual(await self.service.find_similar_sculptures_from_vision(vision), [])
        self.embed.assert_awaited_once_with("Originates from India. Features lotus.")
        self.repo.find_similar_sculptures.assert_awaited_once_with([0.25, 0.75], limit=3)

    async def test_embedding_failure_stops_lookup(self):
        self.embed.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            await self.service.search_sculptures("test")
        self.repo.find_similar_sculptures.assert_not_awaited()

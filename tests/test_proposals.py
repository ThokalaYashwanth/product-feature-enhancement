"""Tests for ProposalManager"""

import pytest
import os
import tempfile
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.proposal_manager import ProposalManager, Proposal, Status, Priority


@pytest.fixture
def manager(tmp_path):
    storage = str(tmp_path / "proposals.json")
    return ProposalManager(storage_path=storage)


@pytest.fixture
def sample_proposal(manager):
    return manager.create(
        title="Dark Mode",
        description="Add dark mode support",
        submitted_by="alice@test.com",
        feature_area="UI/UX",
        priority=Priority.HIGH,
        tags=["design", "accessibility"],
    )


# ── Creation ──────────────────────────────────────────────────────────────────

class TestCreate:
    def test_creates_proposal(self, manager):
        p = manager.create("Title", "Desc", "user@test.com", "API")
        assert p.id is not None
        assert p.title == "Title"

    def test_default_status_is_new(self, manager):
        p = manager.create("T", "D", "u@t.com", "UI")
        assert p.status == Status.NEW

    def test_default_votes_zero(self, manager):
        p = manager.create("T", "D", "u@t.com", "UI")
        assert p.votes == 0

    def test_persists_to_disk(self, manager, sample_proposal):
        manager2 = ProposalManager(storage_path=manager.storage_path)
        found = manager2.get(sample_proposal.id)
        assert found is not None
        assert found.title == sample_proposal.title


# ── Retrieval ─────────────────────────────────────────────────────────────────

class TestGet:
    def test_get_existing(self, manager, sample_proposal):
        found = manager.get(sample_proposal.id)
        assert found.id == sample_proposal.id

    def test_get_missing_returns_none(self, manager):
        assert manager.get("NONEXISTENT") is None

    def test_list_all_returns_all(self, manager):
        manager.create("A", "D", "u@t.com", "API")
        manager.create("B", "D", "u@t.com", "Security")
        assert len(manager.list_all()) == 2


# ── Update ────────────────────────────────────────────────────────────────────

class TestUpdate:
    def test_update_status(self, manager, sample_proposal):
        updated = manager.update_status(sample_proposal.id, Status.APPROVED)
        assert updated.status == Status.APPROVED

    def test_update_invalid_id_returns_none(self, manager):
        result = manager.update_status("BADID", Status.APPROVED)
        assert result is None

    def test_upvote_increments(self, manager, sample_proposal):
        manager.upvote(sample_proposal.id)
        manager.upvote(sample_proposal.id)
        p = manager.get(sample_proposal.id)
        assert p.votes == 2

    def test_add_comment(self, manager, sample_proposal):
        manager.add_comment(sample_proposal.id, "pm@test.com", "Great idea!")
        p = manager.get(sample_proposal.id)
        assert len(p.comments) == 1
        assert p.comments[0]["author"] == "pm@test.com"


# ── Delete ────────────────────────────────────────────────────────────────────

class TestDelete:
    def test_delete_existing(self, manager, sample_proposal):
        result = manager.delete(sample_proposal.id)
        assert result is True
        assert manager.get(sample_proposal.id) is None

    def test_delete_nonexistent(self, manager):
        assert manager.delete("BADID") is False


# ── Filtering & Search ────────────────────────────────────────────────────────

class TestFilter:
    def setup_proposals(self, manager):
        p1 = manager.create("Dark Mode", "Desc", "a@t.com", "UI/UX", Priority.HIGH, ["design"])
        p2 = manager.create("Bulk Import", "Desc", "b@t.com", "Data", Priority.CRITICAL)
        manager.update_status(p1.id, Status.APPROVED)
        return p1, p2

    def test_filter_by_status(self, manager):
        p1, p2 = self.setup_proposals(manager)
        approved = manager.filter_by_status(Status.APPROVED)
        assert any(p.id == p1.id for p in approved)
        assert not any(p.id == p2.id for p in approved)

    def test_filter_by_area(self, manager):
        self.setup_proposals(manager)
        ui_proposals = manager.filter_by_area("UI/UX")
        assert len(ui_proposals) == 1

    def test_filter_by_priority(self, manager):
        self.setup_proposals(manager)
        critical = manager.filter_by_priority(Priority.CRITICAL)
        assert len(critical) == 1

    def test_search_by_title(self, manager):
        self.setup_proposals(manager)
        results = manager.search("dark")
        assert len(results) == 1
        assert results[0].title == "Dark Mode"

    def test_top_voted(self, manager):
        p1, p2 = self.setup_proposals(manager)
        manager.upvote(p2.id)
        manager.upvote(p2.id)
        manager.upvote(p2.id)
        top = manager.top_voted(1)
        assert top[0].id == p2.id


# ── Stats ─────────────────────────────────────────────────────────────────────

class TestStats:
    def test_stats_structure(self, manager, sample_proposal):
        s = manager.stats()
        assert "total" in s
        assert "by_status" in s
        assert "by_priority" in s
        assert "total_votes" in s

    def test_stats_total(self, manager):
        manager.create("A", "D", "u@t.com", "API")
        manager.create("B", "D", "u@t.com", "UI")
        assert manager.stats()["total"] == 2

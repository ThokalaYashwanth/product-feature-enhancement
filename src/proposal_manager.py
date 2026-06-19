"""
Proposal Manager
Core data model and CRUD operations for product feature enhancement proposals.
"""

import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum


class Status(str, Enum):
    NEW = "new"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    IN_PROGRESS = "in_progress"
    SHIPPED = "shipped"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Proposal:
    """Represents a single product feature enhancement proposal."""

    def __init__(
        self,
        title: str,
        description: str,
        submitted_by: str,
        feature_area: str,
        priority: Priority = Priority.MEDIUM,
        tags: Optional[List[str]] = None,
        proposal_id: Optional[str] = None,
    ):
        self.id = proposal_id or str(uuid.uuid4())[:8].upper()
        self.title = title
        self.description = description
        self.submitted_by = submitted_by
        self.feature_area = feature_area
        self.priority = Priority(priority)
        self.tags = tags or []
        self.status = Status.NEW
        self.votes = 0
        self.comments: List[Dict] = []
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "submitted_by": self.submitted_by,
            "feature_area": self.feature_area,
            "priority": self.priority.value,
            "tags": self.tags,
            "status": self.status.value,
            "votes": self.votes,
            "comments": self.comments,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Proposal":
        p = cls(
            title=data["title"],
            description=data["description"],
            submitted_by=data["submitted_by"],
            feature_area=data["feature_area"],
            priority=data.get("priority", Priority.MEDIUM),
            tags=data.get("tags", []),
            proposal_id=data.get("id"),
        )
        p.status = Status(data.get("status", Status.NEW))
        p.votes = data.get("votes", 0)
        p.comments = data.get("comments", [])
        p.created_at = data.get("created_at", p.created_at)
        p.updated_at = data.get("updated_at", p.updated_at)
        return p

    def add_comment(self, author: str, text: str):
        self.comments.append({
            "author": author,
            "text": text,
            "timestamp": datetime.now().isoformat(),
        })
        self.updated_at = datetime.now().isoformat()

    def upvote(self):
        self.votes += 1
        self.updated_at = datetime.now().isoformat()

    def update_status(self, new_status: Status):
        self.status = Status(new_status)
        self.updated_at = datetime.now().isoformat()

    def __repr__(self):
        return f"<Proposal [{self.id}] {self.title!r} | {self.status.value} | votes={self.votes}>"


class ProposalManager:
    """
    Manages a collection of proposals with persistence to JSON.
    """

    def __init__(self, storage_path: str = "data/proposals.json"):
        self.storage_path = storage_path
        os.makedirs(os.path.dirname(storage_path), exist_ok=True)
        self._proposals: Dict[str, Proposal] = {}
        self._load()

    # ── Persistence ────────────────────────────────────────────────────────────

    def _load(self):
        if os.path.exists(self.storage_path):
            with open(self.storage_path) as f:
                data = json.load(f)
            self._proposals = {
                pid: Proposal.from_dict(p) for pid, p in data.items()
            }

    def _save(self):
        with open(self.storage_path, "w") as f:
            json.dump(
                {pid: p.to_dict() for pid, p in self._proposals.items()},
                f,
                indent=2,
            )

    # ── CRUD ───────────────────────────────────────────────────────────────────

    def create(
        self,
        title: str,
        description: str,
        submitted_by: str,
        feature_area: str,
        priority: Priority = Priority.MEDIUM,
        tags: Optional[List[str]] = None,
    ) -> Proposal:
        proposal = Proposal(title, description, submitted_by, feature_area, priority, tags)
        self._proposals[proposal.id] = proposal
        self._save()
        return proposal

    def get(self, proposal_id: str) -> Optional[Proposal]:
        return self._proposals.get(proposal_id)

    def list_all(self) -> List[Proposal]:
        return sorted(self._proposals.values(), key=lambda p: p.created_at, reverse=True)

    def update_status(self, proposal_id: str, status: Status) -> Optional[Proposal]:
        p = self.get(proposal_id)
        if p:
            p.update_status(status)
            self._save()
        return p

    def add_comment(self, proposal_id: str, author: str, text: str) -> Optional[Proposal]:
        p = self.get(proposal_id)
        if p:
            p.add_comment(author, text)
            self._save()
        return p

    def upvote(self, proposal_id: str) -> Optional[Proposal]:
        p = self.get(proposal_id)
        if p:
            p.upvote()
            self._save()
        return p

    def delete(self, proposal_id: str) -> bool:
        if proposal_id in self._proposals:
            del self._proposals[proposal_id]
            self._save()
            return True
        return False

    # ── Filtering & Search ─────────────────────────────────────────────────────

    def filter_by_status(self, status: Status) -> List[Proposal]:
        return [p for p in self._proposals.values() if p.status == Status(status)]

    def filter_by_area(self, feature_area: str) -> List[Proposal]:
        return [p for p in self._proposals.values() if p.feature_area.lower() == feature_area.lower()]

    def filter_by_priority(self, priority: Priority) -> List[Proposal]:
        return [p for p in self._proposals.values() if p.priority == Priority(priority)]

    def search(self, query: str) -> List[Proposal]:
        q = query.lower()
        return [
            p for p in self._proposals.values()
            if q in p.title.lower() or q in p.description.lower() or q in p.tags
        ]

    def top_voted(self, n: int = 10) -> List[Proposal]:
        return sorted(self._proposals.values(), key=lambda p: p.votes, reverse=True)[:n]

    def stats(self) -> Dict:
        proposals = list(self._proposals.values())
        by_status = {}
        by_priority = {}
        by_area = {}
        for p in proposals:
            by_status[p.status.value] = by_status.get(p.status.value, 0) + 1
            by_priority[p.priority.value] = by_priority.get(p.priority.value, 0) + 1
            by_area[p.feature_area] = by_area.get(p.feature_area, 0) + 1
        return {
            "total": len(proposals),
            "by_status": by_status,
            "by_priority": by_priority,
            "by_feature_area": by_area,
            "total_votes": sum(p.votes for p in proposals),
        }

"""
Proposal Report Generator
Exports proposals to HTML dashboard and CSV formats.
"""

import csv
import json
import os
from datetime import datetime
from typing import Dict, List

from src.proposal_manager import Proposal, Status, Priority


PRIORITY_COLOR = {
    "critical": "#c0392b",
    "high": "#e67e22",
    "medium": "#2980b9",
    "low": "#27ae60",
}

STATUS_COLOR = {
    "new": "#7f8c8d",
    "under_review": "#8e44ad",
    "approved": "#27ae60",
    "rejected": "#c0392b",
    "in_progress": "#e67e22",
    "shipped": "#2980b9",
}


class ProposalReporter:
    """Generates reports and exports from proposal data."""

    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    def to_csv(self, proposals: List[Proposal], filename: str = None) -> str:
        filename = filename or f"proposals_{self.ts}.csv"
        path = os.path.join(self.output_dir, filename)
        if not proposals:
            print("[CSV] No proposals to export.")
            return path
        fieldnames = ["id", "title", "submitted_by", "feature_area", "priority",
                      "status", "votes", "tags", "created_at", "updated_at", "description"]
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for p in proposals:
                row = p.to_dict()
                row["tags"] = ", ".join(row["tags"])
                row.pop("comments", None)
                writer.writerow({k: row.get(k, "") for k in fieldnames})
        print(f"[CSV] Exported {len(proposals)} proposals → {path}")
        return path

    def to_html_dashboard(self, proposals: List[Proposal], stats: Dict, filename: str = None) -> str:
        filename = filename or f"dashboard_{self.ts}.html"
        path = os.path.join(self.output_dir, filename)

        def badge(text, color):
            return f'<span style="background:{color};color:white;padding:3px 10px;border-radius:12px;font-size:.75em;font-weight:600">{text}</span>'

        cards = ""
        for p in proposals:
            tags_html = " ".join(
                f'<span style="background:#eef;color:#226;padding:2px 7px;border-radius:8px;font-size:.72em">{t}</span>'
                for t in p.tags
            )
            comments_html = ""
            for c in p.comments[-2:]:  # Show last 2 comments
                comments_html += f'<div style="margin-top:6px;padding:6px 10px;background:#f8f9fa;border-left:3px solid #dee2e6;font-size:.78em"><strong>{c["author"]}</strong>: {c["text"]}</div>'

            cards += f"""
<div style="background:white;border-radius:10px;padding:20px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,.07);border-left:4px solid {PRIORITY_COLOR.get(p.priority.value, '#ccc')}">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:8px">
    <div>
      <span style="font-size:.8em;color:#999;font-weight:600">#{p.id}</span>
      <h3 style="margin:4px 0 8px;color:#1a1a2e">{p.title}</h3>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap">
      {badge(p.priority.value.upper(), PRIORITY_COLOR.get(p.priority.value, '#999'))}
      {badge(p.status.value.replace('_',' ').title(), STATUS_COLOR.get(p.status.value, '#999'))}
    </div>
  </div>
  <p style="color:#555;font-size:.88em;margin:0 0 10px">{p.description}</p>
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
    <div>{tags_html}</div>
    <div style="font-size:.8em;color:#888">
      🏷 {p.feature_area} &nbsp;·&nbsp; 👤 {p.submitted_by} &nbsp;·&nbsp; 👍 {p.votes} votes
    </div>
  </div>
  {comments_html}
</div>"""

        def stat_card(num, label, color="#e94560"):
            return f'<div style="background:white;border-radius:8px;padding:18px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.07)"><div style="font-size:2em;font-weight:700;color:{color}">{num}</div><div style="font-size:.82em;color:#666;margin-top:4px">{label}</div></div>'

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Feature Proposals Dashboard</title>
</head>
<body style="font-family:'Segoe UI',Arial,sans-serif;margin:0;background:#f4f6fb;color:#1a1a2e">
  <div style="background:linear-gradient(135deg,#16213e,#0f3460);color:white;padding:32px 40px">
    <h1 style="margin:0 0 6px;font-size:1.8em">🚀 Product Feature Enhancement Proposals</h1>
    <p style="margin:0;opacity:.7">Dashboard generated {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
  </div>

  <div style="max-width:960px;margin:0 auto;padding:30px 20px">
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:14px;margin-bottom:30px">
      {stat_card(stats.get('total',0), 'Total Proposals')}
      {stat_card(stats.get('by_status',{}).get('new',0), 'New', '#7f8c8d')}
      {stat_card(stats.get('by_status',{}).get('approved',0), 'Approved', '#27ae60')}
      {stat_card(stats.get('by_status',{}).get('shipped',0), 'Shipped', '#2980b9')}
      {stat_card(stats.get('total_votes',0), 'Total Votes', '#8e44ad')}
    </div>

    <h2 style="color:#16213e;margin-bottom:16px">All Proposals</h2>
    {cards if cards else '<p style="color:#999;text-align:center;padding:40px">No proposals yet.</p>'}
  </div>
</body>
</html>"""
        with open(path, "w") as f:
            f.write(html)
        print(f"[HTML] Dashboard saved → {path}")
        return path

    def to_markdown_template(self, filename: str = None) -> str:
        """Export a blank Markdown proposal template."""
        filename = filename or "proposal_template.md"
        path = os.path.join(self.output_dir, filename)
        template = """# Feature Enhancement Proposal

**Proposal ID:** _(auto-assigned)_
**Submitted by:** Your Name
**Date:** {date}
**Feature Area:** e.g. UI/UX, API, Performance, Security, Onboarding
**Priority:** Low / Medium / High / Critical

---

## Problem Statement

> Describe the problem this feature solves. What user pain point does it address?

## Proposed Solution

> Describe the enhancement clearly. What should change, and how?

## User Impact

> Who benefits, and how? Include estimated number of affected users if known.

## Acceptance Criteria

- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Additional Notes / References

> Links to support tickets, analytics, screenshots, or related proposals.

---

_Tags: tag1, tag2_
""".format(date=datetime.now().strftime("%Y-%m-%d"))
        with open(path, "w") as f:
            f.write(template)
        print(f"[MD] Template saved → {path}")
        return path

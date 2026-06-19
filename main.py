"""
Product Feature Enhancement Proposals — CLI

Usage:
    python main.py demo                         # Seed demo data and export dashboard
    python main.py list                         # List all proposals
    python main.py list --status approved       # Filter by status
    python main.py add                          # Interactive proposal creation
    python main.py vote <PROPOSAL_ID>           # Upvote a proposal
    python main.py status <PROPOSAL_ID> <new>  # Update proposal status
    python main.py report                       # Generate HTML dashboard + CSV
    python main.py template                     # Export blank Markdown template
    python main.py stats                        # Show aggregate statistics
"""

import argparse
import sys
from src.proposal_manager import ProposalManager, Priority, Status
from src.reporter import ProposalReporter


def cmd_demo(manager: ProposalManager, reporter: ProposalReporter):
    """Seed demo proposals and generate an initial dashboard."""
    print("Seeding demo proposals...")
    samples = [
        ("Dark Mode Support", "Add a system-aware dark mode to reduce eye strain for users working in low-light environments.", "alice@example.com", "UI/UX", Priority.HIGH, ["design", "accessibility"]),
        ("Bulk CSV Import", "Allow users to upload CSVs to bulk-create records instead of adding them one by one.", "bob@example.com", "Data Management", Priority.CRITICAL, ["import", "productivity"]),
        ("Email Digest Notifications", "Weekly email digest summarising activity, replacing per-event emails to reduce notification fatigue.", "carol@example.com", "Notifications", Priority.MEDIUM, ["email", "settings"]),
        ("API Rate Limit Dashboard", "Show current API usage vs. limits in the developer settings panel.", "dev@example.com", "API", Priority.HIGH, ["developer", "monitoring"]),
        ("Two-Factor Authentication", "Add TOTP-based 2FA as an optional security enhancement for user accounts.", "security@example.com", "Security", Priority.CRITICAL, ["auth", "security"]),
        ("Keyboard Shortcuts", "Implement keyboard shortcuts for the most common actions to speed up power-user workflows.", "ux@example.com", "UI/UX", Priority.LOW, ["accessibility", "productivity"]),
    ]
    for title, desc, by, area, pri, tags in samples:
        p = manager.create(title, desc, by, area, pri, tags)
        # Simulate some activity
        p.upvote(); p.upvote(); p.upvote()
        if area == "Security":
            p.update_status(Status.APPROVED)
        elif area == "API":
            p.update_status(Status.IN_PROGRESS)
            p.add_comment("pm@example.com", "Scheduled for next sprint.")
        manager._save()

    proposals = manager.list_all()
    stats = manager.stats()
    paths = {
        "html": reporter.to_html_dashboard(proposals, stats),
        "csv": reporter.to_csv(proposals),
        "template": reporter.to_markdown_template("templates/proposal_template.md"),
    }
    print("\nDemo complete! Files generated:")
    for k, v in paths.items():
        print(f"  [{k.upper()}] {v}")


def cmd_list(manager: ProposalManager, args):
    proposals = manager.list_all()
    if args.status:
        proposals = manager.filter_by_status(args.status)
    if args.area:
        proposals = manager.filter_by_area(args.area)
    if args.priority:
        proposals = manager.filter_by_priority(args.priority)
    if not proposals:
        print("No proposals found.")
        return
    print(f"\n{'ID':<10} {'STATUS':<14} {'PRI':<10} {'VOTES':<7} {'TITLE'}")
    print("─" * 70)
    for p in proposals:
        print(f"{p.id:<10} {p.status.value:<14} {p.priority.value:<10} {p.votes:<7} {p.title}")
    print(f"\n{len(proposals)} proposal(s) shown.")


def cmd_add(manager: ProposalManager):
    print("\nNew Feature Enhancement Proposal")
    print("─" * 40)
    title = input("Title: ").strip()
    desc = input("Description: ").strip()
    by = input("Submitted by (email): ").strip()
    area = input("Feature area (e.g. UI/UX, API, Security): ").strip()
    pri = input("Priority [low/medium/high/critical] (default: medium): ").strip() or "medium"
    tags_raw = input("Tags (comma-separated, optional): ").strip()
    tags = [t.strip() for t in tags_raw.split(",") if t.strip()]

    try:
        p = manager.create(title, desc, by, area, Priority(pri.lower()), tags)
        print(f"\n✅ Proposal created: #{p.id} — {p.title}")
    except ValueError as e:
        print(f"❌ Error: {e}")


def cmd_vote(manager: ProposalManager, proposal_id: str):
    p = manager.upvote(proposal_id.upper())
    if p:
        print(f"👍 Voted! #{p.id} now has {p.votes} vote(s).")
    else:
        print(f"❌ Proposal '{proposal_id}' not found.")


def cmd_status(manager: ProposalManager, proposal_id: str, new_status: str):
    try:
        p = manager.update_status(proposal_id.upper(), Status(new_status.lower()))
        if p:
            print(f"✅ #{p.id} status updated to: {p.status.value}")
        else:
            print(f"❌ Proposal '{proposal_id}' not found.")
    except ValueError:
        valid = [s.value for s in Status]
        print(f"❌ Invalid status. Choose from: {', '.join(valid)}")


def cmd_report(manager: ProposalManager, reporter: ProposalReporter):
    proposals = manager.list_all()
    stats = manager.stats()
    reporter.to_html_dashboard(proposals, stats)
    reporter.to_csv(proposals)
    reporter.to_markdown_template()


def cmd_stats(manager: ProposalManager):
    s = manager.stats()
    print(f"\n{'═' * 40}")
    print("  PROPOSAL STATISTICS")
    print(f"{'═' * 40}")
    print(f"  Total proposals : {s['total']}")
    print(f"  Total votes     : {s['total_votes']}")
    print("\n  By Status:")
    for k, v in s.get("by_status", {}).items():
        print(f"    {k:<18} {v}")
    print("\n  By Priority:")
    for k, v in s.get("by_priority", {}).items():
        print(f"    {k:<18} {v}")
    print("\n  By Feature Area:")
    for k, v in s.get("by_feature_area", {}).items():
        print(f"    {k:<24} {v}")
    print(f"{'═' * 40}\n")


def main():
    parser = argparse.ArgumentParser(description="Product Feature Enhancement Proposals CLI")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("demo", help="Seed demo data and generate dashboard")
    sub.add_parser("add", help="Add a new proposal interactively")
    sub.add_parser("stats", help="Show statistics")
    sub.add_parser("report", help="Generate HTML dashboard and CSV export")
    sub.add_parser("template", help="Export blank Markdown proposal template")

    list_p = sub.add_parser("list", help="List proposals")
    list_p.add_argument("--status", choices=[s.value for s in Status])
    list_p.add_argument("--area")
    list_p.add_argument("--priority", choices=[p.value for p in Priority])

    vote_p = sub.add_parser("vote", help="Upvote a proposal")
    vote_p.add_argument("proposal_id")

    status_p = sub.add_parser("status", help="Update proposal status")
    status_p.add_argument("proposal_id")
    status_p.add_argument("new_status", choices=[s.value for s in Status])

    args = parser.parse_args()

    manager = ProposalManager(storage_path="data/proposals.json")
    reporter = ProposalReporter(output_dir="reports")

    commands = {
        "demo": lambda: cmd_demo(manager, reporter),
        "list": lambda: cmd_list(manager, args),
        "add": lambda: cmd_add(manager),
        "vote": lambda: cmd_vote(manager, args.proposal_id),
        "status": lambda: cmd_status(manager, args.proposal_id, args.new_status),
        "report": lambda: cmd_report(manager, reporter),
        "template": lambda: reporter.to_markdown_template(),
        "stats": lambda: cmd_stats(manager),
    }

    if args.command in commands:
        commands[args.command]()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
create_topic.py
----------------
Scaffolds a new topic folder for the DevOps Learning Platform.

Usage:
    python create_topic.py Kubernetes
    python create_topic.py Terraform

Creates:
    topics/<Topic>/
        notes/<topic_lower>.txt        (add more .txt files here for more note boxes)
        question/question.txt
        scenario/scenario.txt
        definition/definition.txt
        theoretical_question/theoretical_question.txt
        images/            (empty, .gitkeep placeholder)
        pdfs/              (empty, .gitkeep placeholder)
        links/links.txt

Safe to re-run: existing files/folders are never overwritten.
"""

import sys
import os
from pathlib import Path

# Project root is assumed to be the parent of this script's location
# (python_scripts/create_topic.py -> project root is one level up)
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
TOPICS_DIR = PROJECT_ROOT / "topics"


def default_notes_content(topic_name: str) -> str:
    return (
        f"{topic_name} Introduction\n"
        f"{'=' * (len(topic_name) + 12)}\n\n"
        f"Write your {topic_name} notes here.\n\n"
        f"{{{{ images/example.png }}}}\n\n"
        f"Tip: control image size by adding attributes inside the tag —\n"
        f"{{{{ images/example.png width=400 }}}}\n"
        f"{{{{ images/example.png size=small }}}}  (size: small | medium | large | full)\n\n"
        f"Tip: this topic doesn't have to live in one file. Add more .txt files\n"
        f"to this notes/ folder (e.g. commands.txt, best-practices.txt) and each\n"
        f"one shows up as its own box on the Notes page, named after the file.\n"
    )


def default_question_content() -> str:
    return (
        "1. Sample question goes here?\n"
        "Answer: Sample answer / command goes here\n"
    )


def default_scenario_content() -> str:
    return (
        "Scenario 1:\n"
        "Describe the real-world scenario here.\n\n"
        "Requirements:\n"
        "1. \n"
        "2. \n"
        "3. \n"
    )


def default_definition_content() -> str:
    return (
        "1. Sample Term\n"
        "Answer: Sample definition explaining the term.\n"
    )


def default_theoretical_question_content() -> str:
    return (
        "1. Sample theoretical question goes here?\n"
        "Answer: Sample explanation / conceptual answer goes here.\n"
    )


def default_links_content() -> str:
    return (
        "official_doc = https://example.com/\n"
        "video_link = https://youtube.com/\n"
    )


def create_topic(topic_name: str) -> None:
    topic_name = topic_name.strip()
    if not topic_name:
        print("[ERROR] Topic name cannot be empty.")
        sys.exit(1)

    topic_dir = TOPICS_DIR / topic_name

    # Sub-folders required by every topic
    notes_dir = topic_dir / "notes"
    question_dir = topic_dir / "question"
    scenario_dir = topic_dir / "scenario"
    definition_dir = topic_dir / "definition"
    theoretical_dir = topic_dir / "theoretical_question"
    images_dir = topic_dir / "images"
    pdfs_dir = topic_dir / "pdfs"
    links_dir = topic_dir / "links"

    for d in (notes_dir, question_dir, scenario_dir, definition_dir, theoretical_dir, images_dir, pdfs_dir, links_dir):
        d.mkdir(parents=True, exist_ok=True)

    # File name uses the lowercase topic name, e.g. notes/kubernetes.txt
    files_to_create = {
        notes_dir / f"{topic_name.lower()}.txt": default_notes_content(topic_name),
        question_dir / "question.txt": default_question_content(),
        scenario_dir / "scenario.txt": default_scenario_content(),
        definition_dir / "definition.txt": default_definition_content(),
        theoretical_dir / "theoretical_question.txt": default_theoretical_question_content(),
        links_dir / "links.txt": default_links_content(),
    }

    created, skipped = [], []

    for file_path, content in files_to_create.items():
        if file_path.exists():
            skipped.append(file_path)
            continue
        file_path.write_text(content, encoding="utf-8")
        created.append(file_path)

    # Keep the empty images/ and pdfs/ folders tracked (harmless placeholders)
    for empty_dir in (images_dir, pdfs_dir):
        gitkeep = empty_dir / ".gitkeep"
        if not any(empty_dir.iterdir()):
            gitkeep.touch(exist_ok=True)

    print(f"\n[OK] Topic '{topic_name}' scaffolded at: {topic_dir}\n")

    if created:
        print("Created:")
        for f in created:
            print(f"  + {f.relative_to(PROJECT_ROOT)}")

    if skipped:
        print("\nAlready existed (left untouched):")
        for f in skipped:
            print(f"  = {f.relative_to(PROJECT_ROOT)}")

    print(
        f"\nNext steps:\n"
        f"  1. Add real content inside topics/{topic_name}/notes, question, "
        f"scenario, definition, theoretical_question, images, pdfs, links\n"
        f"  2. Run: python python_scripts/update_js.py\n"
        f"  3. Refresh index.html — '{topic_name}' will appear automatically.\n"
    )


def main():
    if len(sys.argv) != 2:
        print("Usage: python create_topic.py <TopicName>")
        print("Example: python create_topic.py Kubernetes")
        sys.exit(1)

    create_topic(sys.argv[1])


if __name__ == "__main__":
    main()

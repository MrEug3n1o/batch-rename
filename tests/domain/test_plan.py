"""Tests for RenamePlan and collision detection."""

from pathlib import Path

import pytest

from renamer.domain.errors import CollisionError
from renamer.domain.plan import PlanEntry, RenamePlan, build_rename_plan
from renamer.domain.rules.literal import LiteralReplaceRule
from renamer.domain.rules.numbering import NumberingRule


def test_build_plan_literal_replace(tmp_path) -> None:
    root = tmp_path
    rels = [Path("a.txt"), Path("b.txt")]
    rule = LiteralReplaceRule(find="a", replace="x")
    plan = build_rename_plan(root, rels, rule)
    assert len(plan.entries) == 1
    assert plan.entries[0] == PlanEntry(Path("a.txt"), "a.txt", "x.txt")


def test_duplicate_target_raises_collision() -> None:
    root = Path("/tmp/root")
    rels = [Path("a.txt"), Path("b.txt")]
    rule = LiteralReplaceRule(find=".*", replace="same.txt", use_regex=True)
    with pytest.raises(CollisionError, match="same name"):
        build_rename_plan(root, rels, rule)


def test_existing_target_on_disk_raises_collision(tmp_path) -> None:
    root = tmp_path
    (root / "target.txt").write_text("exists")
    rels = [Path("source.txt")]
    rule = LiteralReplaceRule(find="source", replace="target")
    with pytest.raises(CollisionError, match="already exists"):
        build_rename_plan(
            root,
            rels,
            rule,
            existing_paths={root / "target.txt"},
        )


def test_plan_fingerprint_stable() -> None:
    root = Path("/tmp/root")
    rels = [Path("a.txt")]
    rule = NumberingRule(template="{n:03}")
    plan1 = build_rename_plan(root, rels, rule)
    plan2 = build_rename_plan(root, rels, rule)
    assert plan1.fingerprint == plan2.fingerprint
    assert isinstance(plan1, RenamePlan)

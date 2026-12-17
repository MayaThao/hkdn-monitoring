#!/usr/bin/env python3
"""Calculate FR/NFR traceability directly from docs/contributions/test-cases.md.

The script reads the traceability column from the testcase Markdown table.
It does not maintain a separate hard-coded TC -> FR/NFR mapping.
"""

from collections import defaultdict
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[2]
TEST_CASES_FILE = ROOT / "docs" / "contributions" / "test-cases.md"
REQUIREMENTS_FILE = ROOT / "docs" / "requirements" / "requirements-fr-nfr.md"

EXPECTED_TEST_CASES = {f"TC{number:02d}" for number in range(1, 46)}

# FR-29..FR-36 are proposed in the RD-2/RD-3 work and remain uncovered
# until they are approved and represented in the canonical requirements
# and testcase documents.
PROPOSED_FR = {f"FR-{number:02d}" for number in range(29, 37)}

REF_PATTERN = re.compile(
    r"\b(FR|NFR)-(\d{1,2})"
    r"(?:\s*[–—-]\s*(?:(FR|NFR)-)?(\d{1,2}))?\b",
    re.IGNORECASE,
)
TC_PATTERN = re.compile(r"^TC\d{2}$", re.IGNORECASE)


def normalize_requirement(kind: str, number: str) -> str:
    return f"{kind.upper()}-{int(number):02d}"


def parse_references(traceability_cell: str) -> set[str]:
    """Extract FR/NFR references and expand shorthand ranges."""
    refs: set[str] = set()

    for match in REF_PATTERN.finditer(traceability_cell):
        kind, start_text, end_kind, end_text = match.groups()
        kind = kind.upper()
        start = int(start_text)

        if not end_text:
            refs.add(normalize_requirement(kind, str(start)))
            continue

        range_kind = (end_kind or kind).upper()
        end = int(end_text)

        # Only expand ranges within one requirement family.
        if range_kind != kind or end < start:
            refs.add(normalize_requirement(kind, str(start)))
            if range_kind != kind:
                refs.add(normalize_requirement(range_kind, str(end)))
            continue

        # Guard against malformed ranges accidentally expanding too far.
        if end - start > 100:
            refs.add(normalize_requirement(kind, str(start)))
            continue

        for number in range(start, end + 1):
            refs.add(normalize_requirement(kind, str(number)))

    return refs


def load_requirement_universe() -> set[str]:
    """Load requirement IDs from the requirements document when available."""
    requirements: set[str] = set()

    if REQUIREMENTS_FILE.exists():
        content = REQUIREMENTS_FILE.read_text(encoding="utf-8")
        requirements.update(
            normalize_requirement(kind, number)
            for kind, number in re.findall(
                r"\b(FR|NFR)-(\d{1,2})\b", content, flags=re.IGNORECASE
            )
        )

    # Preserve the known baseline requirement range even if the requirements
    # document is incomplete or not present in this checkout.
    requirements.update(f"FR-{number:02d}" for number in range(1, 29))
    requirements.update(f"NFR-{number:02d}" for number in range(1, 17))
    requirements.update(PROPOSED_FR)

    return requirements


def parse_testcase_table(path: Path):
    if not path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy testcase file: {path}\n"
            "Hãy chạy script từ repository có docs/contributions/test-cases.md."
        )

    cases: list[tuple[str, set[str]]] = []
    malformed_rows: list[int] = []

    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue

        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if not cells or not TC_PATTERN.fullmatch(cells[0]):
            continue

        # Columns: ID, Scenario, Name, Priority/Scope, Traceability, ...
        if len(cells) <= 4:
            malformed_rows.append(line_number)
            continue

        case_id = cells[0].upper()
        refs = parse_references(cells[4])
        cases.append((case_id, refs))

    return cases, malformed_rows


def percent(part: int, total: int) -> str:
    return f"{(part / total):.2%}" if total else "n/a"


def main() -> int:
    try:
        cases, malformed_rows = parse_testcase_table(TEST_CASES_FILE)
    except (OSError, UnicodeError, FileNotFoundError) as error:
        print(error, file=sys.stderr)
        return 1

    requirements = load_requirement_universe()
    links: dict[str, set[str]] = defaultdict(set)

    ids = [case_id for case_id, _ in cases]
    unique_ids = set(ids)
    missing = sorted(EXPECTED_TEST_CASES - unique_ids)
    duplicates = sorted(case_id for case_id in unique_ids if ids.count(case_id) > 1)
    unknown_refs: set[str] = set()

    for case_id, refs in cases:
        for ref in refs:
            if ref in requirements:
                links[ref].add(case_id)
            else:
                unknown_refs.add(ref)

    uncovered = sorted(req for req in requirements if not links[req])
    with_trace = sum(bool(refs) for _, refs in cases)
    covered = sum(bool(links[req]) for req in requirements)

    valid_cases = len(EXPECTED_TEST_CASES & unique_ids)

    print(f"Testcase nhận diện: {valid_cases}/45")
    print(f"Testcase có truy vết: {with_trace}/45 ({percent(with_trace, 45)})")

    for kind in ("FR", "NFR"):
        scoped = sorted(req for req in requirements if req.startswith(f"{kind}-"))
        count = sum(bool(links[req]) for req in scoped)
        print(f"{kind}: {count}/{len(scoped)} ({percent(count, len(scoped))})")

    print(
        f"FR/NFR tổng: {covered}/{len(requirements)} "
        f"({percent(covered, len(requirements))})"
    )
    print("TC thiếu:", ", ".join(missing) or "không có")
    print("TC trùng:", ", ".join(duplicates) or "không có")

    if malformed_rows:
        print(
            "Dòng testcase thiếu cột truy vết hợp lệ:",
            ", ".join(map(str, malformed_rows)),
        )


    return 0


if __name__ == "__main__":
    raise SystemExit(main())

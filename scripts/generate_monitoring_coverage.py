#!/usr/bin/env python3
"""Calculate TC-F11 design coverage from a Markdown checklist."""

import argparse
from pathlib import Path


TABLE_HEADING = "#### TC-F11 coverage input table"
RESULT_HEADING = "#### TC-F11 calculated coverage"
START_MARKER = "<!-- TC-F11_COVERAGE_START -->"
END_MARKER = "<!-- TC-F11_COVERAGE_END -->"
ALLOWED_STATUSES = {"covered", "partial", "missing"}


def read_coverage_rows(lines):
    try:
        heading_index = lines.index(TABLE_HEADING)
    except ValueError as exc:
        raise ValueError("Không tìm thấy bảng TC-F11 coverage input table trong file MD") from exc

    table_lines = []
    table_start = None
    for index in range(heading_index + 1, len(lines)):
        if lines[index].strip().startswith("|"):
            if table_start is None:
                table_start = index
            table_lines.append((index, lines[index].strip()))
        elif table_lines:
            break

    if len(table_lines) < 3:
        raise ValueError("Bảng TC-F11 cần header và ít nhất một dòng tiêu chí")

    def cells(line):
        return [part.strip() for part in line.strip("|").split("|")]

    headers = cells(table_lines[0][1])
    rows = []
    for _, line in table_lines[1:]:
        values = cells(line)
        if all(set(value) <= set("-: ") for value in values):
            continue
        if len(values) != len(headers):
            raise ValueError("Một dòng trong bảng TC-F11 có số cột không khớp header")
        rows.append(dict(zip(headers, values)))

    required = {"CheckID", "CoverageStatus"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError("Bảng TC-F11 phải có cột CheckID và CoverageStatus")
    return rows, table_lines[-1][0] + 1


def update_result(report_text, result, table_end):
    lines = report_text.splitlines()
    if START_MARKER in lines and END_MARKER in lines:
        start = lines.index(START_MARKER)
        end = lines.index(END_MARKER)
        if end <= start:
            raise ValueError("Marker kết quả TC-F11 bị sai thứ tự")
        updated = lines[: start + 1] + [result] + lines[end:]
    else:
        block = ["", RESULT_HEADING, "", START_MARKER, result, END_MARKER, ""]
        updated = lines[:table_end] + block + lines[table_end:]
    return "\n".join(updated) + "\n"


def calculate(report_path):
    report_text = report_path.read_text(encoding="utf-8-sig")
    rows, table_end = read_coverage_rows(report_text.splitlines())

    for row in rows:
        status = row["CoverageStatus"].casefold()
        if status not in ALLOWED_STATUSES:
            raise ValueError(
                "{} có CoverageStatus={!r}; chỉ chấp nhận Covered, Partial, Missing".format(
                    row["CheckID"], row["CoverageStatus"]
                )
            )

    total = len(rows)
    covered = sum(row["CoverageStatus"].casefold() == "covered" for row in rows)
    partial = sum(row["CoverageStatus"].casefold() == "partial" for row in rows)
    missing = sum(row["CoverageStatus"].casefold() == "missing" for row in rows)
    percentage = covered / total * 100 if total else 0.0
    result = (
        "**TC-F11 design coverage: {}/{} = {:.2f}%** "
        "(Covered: {}; Partial: {}; Missing: {})."
    ).format(covered, total, percentage, covered, partial, missing)

    updated = update_result(report_text, result, table_end)
    report_path.write_text(updated, encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Tính riêng coverage TC-F11 và ghi kết quả vào file Markdown."
    )
    parser.add_argument(
        "report",
        type=Path,
        help="Đường dẫn file MD có bảng TC-F11, ví dụ docs/contributions/N4_TestScope.md",
    )
    args = parser.parse_args()
    if not args.report.is_file():
        raise SystemExit("Không tìm thấy file MD: {}".format(args.report))
    result = calculate(args.report)
    print(result)
    print("Đã cập nhật file: {}".format(args.report.resolve()))


if __name__ == "__main__":
    main()

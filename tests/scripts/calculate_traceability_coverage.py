import re
from collections import defaultdict

DATA = """
01,03,05|01,16,21-23,27|01-03
02,04,06|16,23|02-03
07|02,17,21-24,27|01,12
08|02,07,17|
09|23-24,27|02
10|03,18,21-23,27|01
11,14|03,18|
12|18,23,27|02
13|03,18,21-23|02
15|18,23|02
16|04,19,21-23,27|01
17|04-05,19|
18|19,23,27|02
19|05,19,21-23,27|
20|19,23|02
21|07,20-23,27|01,03,13
22|07,20-21,26|
23|20,23,27|02-03
24|08,20-21,27|13
25|08,20|
26|01,05,07,09|
27|11,14|
28|12-14|
29|09,21,24|
30|21-22,25|14
31|23,25|02,14
32|26|08
33|15,28|07,09
34|22|01
35|23|02
36||03
37|07|04
38||05
39|10|06
40||10
41|09,21|11
42||12
43|08,20|13
44||15
45|10,15|16
""".strip().splitlines()


def numbers(value):
    result = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        ends = part.split("-", 1)
        start = int(ends[0])
        stop = int(ends[1]) if len(ends) == 2 else start
        result.update(range(start, stop + 1))
    return result


cases = []
for row in DATA:
    case_ids, fr_values, nfr_values = row.split("|")
    refs = {f"FR-{n:02d}" for n in numbers(fr_values)}
    refs.update(f"NFR-{n:02d}" for n in numbers(nfr_values))
    for number in numbers(case_ids):
        cases.append((f"TC{number:02d}", refs))

requirements = {f"FR-{n:02d}": "FR" for n in range(1, 29)}
requirements.update({f"NFR-{n:02d}": "NFR" for n in range(1, 17)})
links = defaultdict(set)
for case_id, refs in cases:
    for ref in refs:
        if ref in requirements:
            links[ref].add(case_id)

expected = {f"TC{n:02d}" for n in range(1, 46)}
ids = [case_id for case_id, _ in cases]
missing = sorted(expected - set(ids))
duplicates = sorted(case_id for case_id in set(ids) if ids.count(case_id) > 1)
uncovered = sorted(req for req in requirements if not links[req])
with_trace = sum(bool(refs) for _, refs in cases)
covered = sum(bool(links[req]) for req in requirements)

print(f"Testcase: {len(expected & set(ids))}/45")
print(f"Có truy vết: {with_trace}/45 ({with_trace / 45:.2%})")
for kind in ("FR", "NFR"):
    scoped = [req for req, req_kind in requirements.items() if req_kind == kind]
    count = sum(bool(links[req]) for req in scoped)
    print(f"{kind}: {count}/{len(scoped)} ({count / len(scoped):.2%})")
print(f"FR/NFR tổng: {covered}/{len(requirements)} ({covered / len(requirements):.2%})")
print("TC thiếu:", ", ".join(missing) or "không có")
print("TC trùng:", ", ".join(duplicates) or "không có")
print("Yêu cầu chưa phủ:", ", ".join(uncovered) or "không có")

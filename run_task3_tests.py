"""Run AST and type-check expectations for the Task 3 files without interpreter.py."""
from pathlib import Path
from minilang_kit.parser import parse
from minilang_kit.typechecker import check
from minilang_kit.errors import MiniLangError

ROOT = Path(__file__).parent
paths = sorted((ROOT / "tests").rglob("*.ml"))
passed = total = 0
for path in paths:
    source_lines = path.read_text(encoding="utf-8").splitlines()
    source = "\n".join(line for line in source_lines if not line.lstrip().startswith("#"))
    expected = {}
    for line in source_lines:
        stripped = line.strip()
        if stripped.startswith("# expect ") and ":" in stripped:
            key, value = stripped[len("# expect "):].split(":", 1)
            expected[key.strip()] = value.strip()
    if not expected:
        continue
    try:
        tree = parse(source)
        actual_ast = tree.sexp()
        actual_check = None
        try:
            check(tree)
            actual_check = "OK"
        except MiniLangError as exc:
            actual_check = str(exc)
    except MiniLangError as exc:
        actual_ast = str(exc)
        actual_check = None
    for key, actual in (("ast", actual_ast), ("check", actual_check)):
        if key not in expected:
            continue
        total += 1
        ok = actual is not None and (actual.startswith(expected[key]) if expected[key].startswith(("PARSE ERROR", "TYPE ERROR", "RUNTIME ERROR")) else actual == expected[key])
        passed += int(ok)
        print(f"{'PASS' if ok else 'FAIL'} {path.relative_to(ROOT)} [{key}]" + ("" if ok else f" expected={expected[key]!r} actual={actual!r}"))
print(f"\n{passed}/{total} Task 3 AST/check expectations passed.")
raise SystemExit(0 if total and passed == total else 1)

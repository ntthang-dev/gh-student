#!/usr/bin/env python3
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

def main():
    classroom = os.environ.get("CLASSROOM", "")
    assignment = os.environ.get("ASSIGNMENT", "")
    username = os.environ.get("USERNAME", "")
    submission = os.environ.get("SUBMISSION_TAG", "")
    commit_url = os.environ.get("COMMIT_URL", "")
    release_url = os.environ.get("RELEASE_URL", "")
    review_url = os.environ.get("REVIEW_URL", "") or commit_url

    print(f"autograder: classroom={classroom!r} assignment={assignment!r} username={username!r}")

    tests = []

    # 1. Run make clean & make test
    print("autograder: running make clean && make test")
    proc_test = subprocess.run(
        "make clean && make test",
        shell=True,
        capture_output=True,
        text=True,
        check=False
    )

    # Output compile/test stdout/stderr for Actions logs
    if proc_test.stdout:
        print("=== Test Output ===")
        print(proc_test.stdout)
    if proc_test.stderr:
        print("=== Test Stderr ===")
        print(proc_test.stderr)

    unity_pattern = re.compile(r"^([^:\s]+):(\d+):([a-zA-Z0-9_]+):(PASS|FAIL)(?::(.*))?$")
    
    unity_tests_found = False
    for line in proc_test.stdout.splitlines():
        match = unity_pattern.match(line.strip())
        if match:
            unity_tests_found = True
            filename = match.group(1)
            line_num = match.group(2)
            test_name = match.group(3)
            status = match.group(4)
            detail = match.group(5)
            
            passed = (status == "PASS")
            msg = f"Unity Test: {test_name} ({filename}:{line_num})"
            if detail:
                msg += f" - {detail.strip()}"
            
            tests.append({
                "test-name": msg,
                "passed": passed,
                "score": 1 if passed else 0,
                "max-score": 1
            })

    if not unity_tests_found:
        # Compilation error or execution crashed
        tests.append({
            "test-name": "C Compilation & Test Execution",
            "passed": False,
            "score": 0,
            "max-score": 1
        })
        print("autograder: no Unity test results parsed. Marking compilation/execution as FAILED.")

    # 2. Run make bench
    print("autograder: running make bench")
    proc_bench = subprocess.run(
        "make bench",
        shell=True,
        capture_output=True,
        text=True,
        check=False
    )

    if proc_bench.stdout:
        print("=== Benchmark Output ===")
        print(proc_bench.stdout)
    if proc_bench.stderr:
        print("=== Benchmark Stderr ===")
        print(proc_bench.stderr)

    # Benchmark compilation and execution check
    bench_success = (proc_bench.returncode == 0)
    tests.append({
        "test-name": "Benchmark Compilation & Execution",
        "passed": bench_success,
        "score": 1 if bench_success else 0,
        "max-score": 1
    })

    # Memory leak check
    leak_check_passed = False
    leak_msg = "Could not parse memory leak stats"
    if bench_success:
        leak_pattern = re.compile(r"Current leaks:\s*(\d+)\s*bytes", re.IGNORECASE)
        leak_match = leak_pattern.search(proc_bench.stdout)
        if leak_match:
            leaks = int(leak_match.group(1))
            if leaks == 0:
                leak_check_passed = True
                leak_msg = "No memory leaks detected"
            else:
                leak_check_passed = False
                leak_msg = f"Memory leak detected: {leaks} bytes leaked"
        else:
            leak_msg = "Current leaks stat not found in make bench output"
    else:
        leak_msg = "Skipped (benchmark failed to compile or run)"

    tests.append({
        "test-name": f"Memory Leak Check ({leak_msg})",
        "passed": leak_check_passed,
        "score": 1 if leak_check_passed else 0,
        "max-score": 1
    })

    # Write result.json
    score = sum(t["score"] for t in tests)
    max_score = sum(t["max-score"] for t in tests)
    
    result = {
        "schema": "classroom50/result/v1",
        "classroom": classroom,
        "assignment": assignment,
        "usernames": [username] if username else [],
        "submission": submission,
        "commit": commit_url,
        "release": release_url,
        "review": review_url,
        "datetime": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": score,
        "max-score": max_score,
        "tests": tests
    }

    Path("result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"autograder: successfully wrote result.json with score {score}/{max_score}")
    sys.exit(0)

if __name__ == "__main__":
    main()

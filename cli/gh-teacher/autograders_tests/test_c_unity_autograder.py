import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

C_UNITY_AUTOGRADER_PATH = Path(__file__).resolve().parent.parent.parent.parent / "examples" / "autograders" / "c-unity" / "autograder.py"

BASE_ENV = {
    "CLASSROOM": "c-test-classroom",
    "ASSIGNMENT": "helloworld",
    "USERNAME": "bob",
    "SUBMISSION_TAG": "submit/1",
    "COMMIT_URL": "https://github.com/c-test/commit/123",
    "RELEASE_URL": "https://github.com/c-test/releases/123",
}

@patch("subprocess.run")
def test_c_autograder_success(mock_run, tmp_path):
    # Mock make clean && make test
    mock_test_proc = MagicMock()
    mock_test_proc.returncode = 0
    mock_test_proc.stdout = """
Running unit tests...
testhelloworld.c:22:test_not_null:PASS
testhelloworld.c:23:test_exact_match:PASS
-----------------------
2 Tests 0 Failures 0 Ignored
OK
"""
    mock_test_proc.stderr = ""

    # Mock make bench
    mock_bench_proc = MagicMock()
    mock_bench_proc.returncode = 0
    mock_bench_proc.stdout = """
=== Memory Stats ===
Total allocations: 5
Total bytes allocated: 120 bytes
Peak heap usage: 40 bytes
Current leaks: 0 bytes
"""
    mock_bench_proc.stderr = ""

    # Intercept calls
    def side_effect(cmd, *args, **kwargs):
        if "make clean && make test" in cmd:
            return mock_test_proc
        elif "make bench" in cmd:
            return mock_bench_proc
        return MagicMock(returncode=0, stdout="", stderr="")

    mock_run.side_effect = side_effect

    # Import the autograder script dynamically
    import importlib.util
    spec = importlib.util.spec_from_file_location("autograder", C_UNITY_AUTOGRADER_PATH)
    autograder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(autograder)

    # Set env vars and cwd
    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        with patch.dict(os.environ, {**BASE_ENV, "GITHUB_OUTPUT": str(tmp_path / "gh_output")}):
            with pytest.raises(SystemExit) as excinfo:
                autograder.main()
            assert excinfo.value.code == 0
    finally:
        os.chdir(old_cwd)

    # Verify result.json
    result_path = tmp_path / "result.json"
    assert result_path.is_file()
    result = json.loads(result_path.read_text())

    assert result["score"] == 4  # 2 Unity tests + 1 benchmark execution + 1 memory leak check
    assert result["max-score"] == 4
    assert len(result["tests"]) == 4
    assert result["tests"][0]["test-name"] == "Unity Test: test_not_null (testhelloworld.c:22)"
    assert result["tests"][0]["passed"] is True
    assert result["tests"][1]["test-name"] == "Unity Test: test_exact_match (testhelloworld.c:23)"
    assert result["tests"][1]["passed"] is True
    assert "Memory Leak Check (No memory leaks detected)" in result["tests"][3]["test-name"]
    assert result["tests"][3]["passed"] is True


@patch("subprocess.run")
def test_c_autograder_failures_and_leaks(mock_run, tmp_path):
    # Mock failures and memory leaks
    mock_test_proc = MagicMock()
    mock_test_proc.returncode = 1
    mock_test_proc.stdout = """
Running unit tests...
testhelloworld.c:22:test_not_null:PASS
testhelloworld.c:23:test_exact_match:FAIL: Expected 13 Was 12
-----------------------
2 Tests 1 Failures 0 Ignored
FAIL
"""
    mock_test_proc.stderr = ""

    # Mock make bench
    mock_bench_proc = MagicMock()
    mock_bench_proc.returncode = 0
    mock_bench_proc.stdout = """
=== Memory Stats ===
Total allocations: 5
Total bytes allocated: 120 bytes
Peak heap usage: 40 bytes
Current leaks: 16 bytes
"""
    mock_bench_proc.stderr = ""

    def side_effect(cmd, *args, **kwargs):
        if "make clean && make test" in cmd:
            return mock_test_proc
        elif "make bench" in cmd:
            return mock_bench_proc
        return MagicMock(returncode=0, stdout="", stderr="")

    mock_run.side_effect = side_effect

    import importlib.util
    spec = importlib.util.spec_from_file_location("autograder", C_UNITY_AUTOGRADER_PATH)
    autograder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(autograder)

    old_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        with patch.dict(os.environ, {**BASE_ENV, "GITHUB_OUTPUT": str(tmp_path / "gh_output")}):
            with pytest.raises(SystemExit) as excinfo:
                autograder.main()
            assert excinfo.value.code == 0
    finally:
        os.chdir(old_cwd)

    result_path = tmp_path / "result.json"
    assert result_path.is_file()
    result = json.loads(result_path.read_text())

    assert result["score"] == 2  # 1 passed Unity test + 1 benchmark execution. 1 Unity test failed, 1 memory leak failed
    assert result["max-score"] == 4
    assert result["tests"][0]["passed"] is True
    assert result["tests"][1]["passed"] is False
    assert result["tests"][2]["passed"] is True  # Benchmark compiled ok
    assert result["tests"][3]["passed"] is False  # Memory leaked
    assert "Memory Leak Check (Memory leak detected: 16 bytes leaked)" in result["tests"][3]["test-name"]

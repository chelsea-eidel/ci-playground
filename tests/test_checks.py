from __future__ import annotations

import os
from ci_playground.checks import env_vars_check, files_exist_check, python_runtime_check, url_reachability_check


def test_python_runtime_check_ok():
    r = python_runtime_check()
    assert r.ok
    assert "python_version" in r.details


def test_env_vars_check_missing():
    os.environ.pop("CI_PLAYGROUND_TEST_ENV", None)
    r = env_vars_check(["CI_PLAYGROUND_TEST_ENV"])
    assert not r.ok
    assert "CI_PLAYGROUND_TEST_ENV" in r.details["missing"]


def test_env_vars_check_present():
    os.environ["CI_PLAYGROUND_TEST_ENV"] = "1"
    r = env_vars_check(["CI_PLAYGROUND_TEST_ENV"])
    assert r.ok


def test_files_exist_check(tmp_path):
    f = tmp_path / "x.txt"
    f.write_text("hi", encoding="utf-8")
    r = files_exist_check([str(f)])
    assert r.ok


def test_url_reachability_invalid_url_fails():
    r = url_reachability_check(["not-a-url"])
    assert not r.ok
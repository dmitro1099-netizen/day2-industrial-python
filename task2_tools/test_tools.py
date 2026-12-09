from pathlib import Path
import pytest
import decorators
from log_reader import iter_matching_lines
def test_log_reader_yields_only_matching_lines(tmp_path: Path) -> None:
    log = tmp_path / "sample.log"
    log.write_text("INFO start\nERROR timeout\nINFO done\n", encoding="utf-8")
    assert list(iter_matching_lines(log)) == [(2, "ERROR timeout")]
def test_retry_succeeds_after_transient_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    delays: list[float] = []
    monkeypatch.setattr(decorators, "sleep", delays.append)
    calls = 0
    @decorators.retry(attempts=3, base_delay=0.1)
    def unstable() -> str:
        nonlocal calls
        calls += 1
        if calls < 3:
            raise TimeoutError("временная ошибка")
        return "ok"
    assert unstable() == "ok"
    assert calls == 3
    assert delays == [0.1, 0.2]
def test_retry_reraises_after_last_attempt(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(decorators, "sleep", lambda _: None)
    calls = 0
    @decorators.retry(attempts=2, base_delay=0)
    def always_fails() -> None:
        nonlocal calls
        calls += 1
        raise TimeoutError("не удалось")
    with pytest.raises(TimeoutError, match="не удалось"):
        always_fails()
    assert calls == 2
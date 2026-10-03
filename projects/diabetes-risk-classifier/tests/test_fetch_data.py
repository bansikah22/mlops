import pytest

from diabetes_risk import fetch_data


def test_fetch_reports_openml_retrieval_failures(tmp_path, monkeypatch) -> None:
    def fail_fetch(**_kwargs):
        raise OSError("network unavailable")

    monkeypatch.setattr(fetch_data, "fetch_openml", fail_fetch)

    with pytest.raises(RuntimeError, match="Failed to fetch OpenML dataset 37"):
        fetch_data.fetch(tmp_path)
"""The loading page of the panel while its page is built (`panel/loading.py`)."""
from __future__ import annotations

from littlelib.midi.mapper.panel.loading import REFRESH, TAIL, Loading, loadingPage


def test_the_building_page_reloads_itself_and_loads_nothing() -> None:
    page = loadingPage("")
    assert REFRESH in page
    assert 'class="running"' in page
    assert "<script" not in page and "http" not in page.replace('http-equiv="refresh"', "")


def test_a_failed_build_shows_its_output_escaped_and_stays() -> None:
    page = loadingPage("x" * TAIL + "<error> & end")
    assert REFRESH not in page
    assert 'class="failed"' in page
    assert "&lt;error&gt; &amp; end" in page
    assert "x" * TAIL not in page


def test_the_loading_page_shows_while_a_build_runs_and_after_it_failed() -> None:
    loading = Loading()
    assert loading.page() is None
    loading.started()
    assert loading.page() == loadingPage("")
    loading.ended("broken")
    assert loading.page() == loadingPage("broken")
    loading.started()
    assert loading.failure == ""
    loading.ended()
    assert loading.page() is None


def test_opening_with_a_built_page_dismisses_a_failure_but_not_a_build() -> None:
    loading = Loading()
    assert not loading.dismiss()
    loading.ended("broken")
    assert loading.dismiss()
    assert loading.page() is None
    loading.started()
    assert loading.dismiss()
    assert loading.running

"""Claims of the web link (`weblink/link.py`): the claim call after each hello and on entering the panel,
single-use codes that expire, the last claim, a reload."""
from __future__ import annotations

from littlelib.midi.mapper.weblink.codes import LIFETIME

from .weblink_helpers import World


def test_a_hello_is_welcomed_joins_the_host_and_asks_the_web_render_top_for_a_claim() -> None:
    world = World()
    world.join("a")
    assert world.server.texts == [("a", {"type": "link.welcome", "version": 1})]
    assert world.joined == ["a"]
    world.claim("a", world.render.code())
    assert world.link.panel == "a"


def test_a_used_an_unknown_and_an_expired_code_claim_nothing() -> None:
    world = World()
    world.join("a")
    used = world.render.code()
    world.claim("a", used)
    world.join("b")
    world.claim("b", used)
    world.claim("b", "made-up")
    assert world.link.panel == "a"
    world.join("c")
    world.now += LIFETIME + 1
    world.claim("c", world.render.code())
    assert world.link.panel == "a"


def test_a_second_claim_of_the_same_page_keeps_its_cursor_and_the_last_claim_wins() -> None:
    world = World()
    world.join("panel")
    world.claim("panel", world.render.code())
    world.link.inside(True)
    world.point("panel", "text")
    world.join("phone")
    world.claim("panel", world.render.code())
    assert (world.link.panel, world.cursor()) == ("panel", "ibeam")
    world.join("tab")
    world.claim("tab", world.render.code())
    assert (world.link.panel, world.cursor()) == ("tab", "pointer")


def test_a_reload_releases_the_panel_and_its_new_page_claims_again() -> None:
    world = World()
    world.join("old")
    world.claim("old", world.render.code())
    world.link.inside(True)
    world.point("old", "crosshair")
    world.link.close("old")
    assert (world.link.panel, world.cursor()) == (None, "pointer")
    world.join("new")
    assert len(world.render.scripts) == 2
    world.claim("new", world.render.code())
    assert world.link.panel == "new"


def test_entering_the_panel_without_a_claimed_page_asks_again_once() -> None:
    world = World()
    world.link.inside(True)
    assert world.render.scripts == []
    world.join("panel")
    world.link.inside(False)
    world.link.inside(True)
    world.link.inside(True)
    assert len(world.render.scripts) == 2
    world.claim("panel", world.render.code())
    world.link.inside(False)
    world.link.inside(True)
    assert len(world.render.scripts) == 2

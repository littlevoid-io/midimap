"""The web link (`weblink/link.py`): handshake, refused sockets, a stopped server, a link made again, the
cursor, messages to every page and to the panel only."""
from __future__ import annotations

import json

from .weblink_helpers import ACCEPTED, HELLO, World


def test_only_the_claimed_page_sets_the_cursor_and_only_while_the_pointer_is_inside() -> None:
    world = World()
    world.join("panel")
    world.claim("panel", world.render.code())
    world.join("phone")
    world.point("phone", "text")
    world.link.inside(True)
    assert world.cursor() == "pointer"
    world.point("panel", "grab")
    assert world.cursor() == "linkselect"
    world.link.inside(False)
    assert world.cursor() == "pointer"
    world.link.inside(True)
    assert world.cursor() == "linkselect"


def test_a_stopped_server_forgets_every_page_and_reconnects_say_hello_again() -> None:
    world = World()
    world.join("a")
    world.claim("a", world.render.code())
    world.link.stopped()
    world.link.send({"type": "state"})
    assert (world.link.panel, world.server.texts[1:]) == (None, [])
    world.join("a2")
    world.claim("a2", world.render.code())
    assert world.link.panel == "a2"


def test_a_link_made_again_closes_a_page_it_does_not_know_so_that_it_says_hello_again() -> None:
    world = World()
    world.join("a")
    world.link = world.make()
    world.link.receive("a", json.dumps({"type": "select", "controls": []}))
    assert (world.server.closed, world.received) == (["a"], [])
    world.join("a3")
    assert world.joined == ["a", "a3"]


def test_refused_sockets_a_message_before_the_hello_and_another_version_are_closed() -> None:
    world = World()
    world.link.open("stranger", "/?key=wrong")
    world.link.receive("stranger", HELLO)
    world.link.open("early", ACCEPTED)
    world.link.receive("early", json.dumps({"type": "select", "controls": []}))
    world.link.open("future", ACCEPTED)
    world.link.receive("future", json.dumps({"type": "link.hello", "version": 2}))
    assert world.server.closed == ["stranger", "stranger", "early", "future"]
    assert (world.received, world.joined, world.render.scripts) == ([], [], [])


def test_host_messages_reach_welcomed_pages_and_panel_messages_the_claimed_page_only() -> None:
    world = World()
    world.link.open("waiting", ACCEPTED)
    world.join("panel")
    world.join("phone")
    world.link.sendPanel({"type": "pointer", "u": 0.5, "v": 0.5})
    world.claim("panel", world.render.code())
    world.server.texts.clear()
    world.link.send({"type": "leave"})
    world.link.sendPanel({"type": "keys", "ctrl": True, "shift": False})
    world.link.receive("phone", json.dumps({"type": "select", "controls": ["k1"]}))
    assert world.server.texts == [("panel", {"type": "leave"}), ("phone", {"type": "leave"}),
                                  ("panel", {"type": "keys", "ctrl": True, "shift": False})]
    assert world.received == [("phone", {"type": "select", "controls": ["k1"]})]


def test_close_all_closes_every_socket_and_releases_the_panel() -> None:
    world = World()
    world.join("a")
    world.join("b")
    world.claim("b", world.render.code())
    world.link.closeAll()
    assert (world.server.closed, world.link.panel) == (["a", "b"], None)


def test_move_and_resize_cursors_map_to_the_arrow_cursors_and_unknown_ones_to_the_arrow() -> None:
    from littlelib.midi.mapper.weblink.cursor import ARROW, cursorOf

    assert [cursorOf(name) for name in ("move", "ns-resize", "ew-resize")] == ["arrowAll", "arrowUpDown", "arrowLeftRight"]
    assert cursorOf("not-allowed") == ARROW


def test_only_the_claimed_page_reports_its_size_in_device_pixels() -> None:
    world = World()
    world.join("panel")
    world.join("phone")
    world.size("panel", 1100, 600, 1)
    world.claim("panel", world.render.code())
    world.size("phone", 390, 844, 3)
    world.size("panel", 733.5, 400, 1.5)
    assert world.sizes == [(1100, 600)]


def test_a_repaint_request_goes_to_the_claimed_page_only() -> None:
    world = World()
    world.join("panel")
    world.link.repaint()
    world.claim("panel", world.render.code())
    world.join("phone")
    world.link.repaint()
    assert [text for text in world.server.texts if text[1]["type"] == "link.repaint"] == [
        ("panel", {"type": "link.repaint"})]

"""`entities_update_entity_name` — rename an entity and/or set its aliases.

WS `config/entity_registry/update` (HA core 2026.12
`components/config/entity_registry.py` `websocket_update_entity`) takes
`aliases` as a list whose items are a string or null: null stands for the
entity's computed name, HA strips each string and drops empty ones, and the
list replaces the stored aliases as a whole. Only the fields the caller
passes may reach HA; calling with neither `name` nor `aliases` is a caller
error that must not reach HA at all.
"""
from __future__ import annotations

import asyncio

import pytest
from fastmcp import Client

import ha_client as ha
from tools import entities

update_entity_name = getattr(entities.update_entity_name, "fn", entities.update_entity_name)

_UPDATE = "config/entity_registry/update"


@pytest.fixture
def ws_calls(monkeypatch):
    calls: list[tuple[str, dict]] = []

    def fake_ws_call(msg_type, **kwargs):
        calls.append((msg_type, kwargs))
        return {"entity_entry": {"entity_id": kwargs["entity_id"], "name": kwargs.get("name")}}

    monkeypatch.setattr(ha, "_ws_call", fake_ws_call)
    return calls


def _call_over_mcp(arguments: dict):
    async def go():
        async with Client(entities.mcp) as client:
            return await client.call_tool("update_entity_name", arguments, raise_on_error=False)

    return asyncio.run(go())


def test_only_name_sends_only_name(ws_calls):
    update_entity_name(entity_id="switch.floor_loop_1", name="Kitchen loop")

    assert ws_calls == [(_UPDATE, {"entity_id": "switch.floor_loop_1", "name": "Kitchen loop"})]


def test_name_still_works_positionally(ws_calls):
    update_entity_name("switch.floor_loop_1", "Kitchen loop")

    assert ws_calls == [(_UPDATE, {"entity_id": "switch.floor_loop_1", "name": "Kitchen loop"})]


def test_only_aliases_sends_only_aliases(ws_calls):
    update_entity_name(entity_id="switch.floor_loop_1", aliases=["kitchen floor", "loop one"])

    assert ws_calls == [(_UPDATE, {"entity_id": "switch.floor_loop_1", "aliases": ["kitchen floor", "loop one"]})]


def test_name_and_aliases_are_sent_together(ws_calls):
    update_entity_name(entity_id="switch.floor_loop_1", name="Kitchen loop", aliases=["kitchen floor"])

    assert ws_calls == [
        (_UPDATE, {"entity_id": "switch.floor_loop_1", "name": "Kitchen loop", "aliases": ["kitchen floor"]})
    ]


def test_empty_aliases_list_is_sent_to_clear_aliases(ws_calls):
    update_entity_name(entity_id="switch.floor_loop_1", aliases=[])

    assert ws_calls == [(_UPDATE, {"entity_id": "switch.floor_loop_1", "aliases": []})]


def test_neither_name_nor_aliases_raises_without_calling_ha(ws_calls):
    with pytest.raises(ValueError, match="name.*aliases"):
        update_entity_name(entity_id="switch.floor_loop_1")

    assert ws_calls == []


def test_null_alias_item_is_forwarded_over_mcp(ws_calls):
    result = _call_over_mcp({"entity_id": "switch.floor_loop_1", "aliases": [None, "kitchen floor"]})

    assert not result.is_error
    assert ws_calls == [(_UPDATE, {"entity_id": "switch.floor_loop_1", "aliases": [None, "kitchen floor"]})]


def test_aliases_only_call_over_mcp_omits_name(ws_calls):
    result = _call_over_mcp({"entity_id": "switch.floor_loop_1", "aliases": []})

    assert not result.is_error
    assert ws_calls == [(_UPDATE, {"entity_id": "switch.floor_loop_1", "aliases": []})]


def test_blank_alias_is_rejected_over_mcp_without_calling_ha(ws_calls):
    result = _call_over_mcp({"entity_id": "switch.floor_loop_1", "aliases": ["kitchen floor", "   "]})

    assert result.is_error
    assert ws_calls == []


def test_no_field_over_mcp_is_an_error_without_calling_ha(ws_calls):
    result = _call_over_mcp({"entity_id": "switch.floor_loop_1"})

    assert result.is_error
    assert ws_calls == []

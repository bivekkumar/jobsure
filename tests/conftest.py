import socket

import pytest


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Phase 2 must make no network requests: any attempt to connect fails the test."""

    def blocked(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)
    monkeypatch.setattr(socket, "getaddrinfo", blocked)

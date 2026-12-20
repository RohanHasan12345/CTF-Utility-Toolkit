"""Unit tests for the isolated Docker machine manager.

These tests mock the Docker daemon, so they run in CI without Docker Desktop.
"""

import io
import tarfile
from unittest.mock import MagicMock

from app.services.docker_manager import DockerManager


def test_flag_archive_contains_only_the_instance_flag():
    """The runtime archive must contain a readable flag file with safe mode."""
    archive_bytes = DockerManager._flag_archive("CTF{unique_test_flag}")

    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:") as archive:
        members = archive.getmembers()
        assert [member.name for member in members] == ["flag.txt"]
        assert members[0].mode == 0o444
        assert members[0].uid == 0
        assert members[0].gid == 0
        assert archive.extractfile("flag.txt").read() == b"CTF{unique_test_flag}\n"


def test_container_is_created_with_restrictive_runtime_options():
    """The manager must apply network, privilege, filesystem and resource limits."""
    manager = DockerManager.__new__(DockerManager)
    manager.client = MagicMock()

    container = MagicMock()
    container.put_archive.return_value = True
    manager.client.containers.run.return_value = container

    created = manager.create_instance(
        image="ctf-linux-basics:v1",
        flag="CTF{instance_flag}",
        labels={"ctf.instance_id": "test-instance"},
    )

    assert created is container
    kwargs = manager.client.containers.run.call_args.kwargs
    assert kwargs["network_mode"] == "none"
    assert kwargs["user"] == "ctf"
    assert kwargs["read_only"] is True
    assert kwargs["mem_limit"] == "256m"
    assert kwargs["nano_cpus"] == 500_000_000
    assert kwargs["pids_limit"] == 128
    assert kwargs["cap_drop"] == ["ALL"]
    assert "no-new-privileges:true" in kwargs["security_opt"]
    assert "/opt/ctf/.vault" in kwargs["tmpfs"]

    destination, archive_bytes = container.put_archive.call_args.args
    assert destination == "/opt/ctf/.vault"
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:") as archive:
        assert archive.extractfile("flag.txt").read() == b"CTF{instance_flag}\n"


def test_failed_flag_injection_removes_the_container():
    """A partially initialized container must never be left running."""
    manager = DockerManager.__new__(DockerManager)
    manager.client = MagicMock()
    container = MagicMock()
    container.put_archive.return_value = False
    manager.client.containers.run.return_value = container

    try:
        manager.create_instance("ctf-linux-basics:v1", "CTF{flag}", {})
        assert False, "Expected flag injection to fail"
    except RuntimeError as exc:
        assert "inject" in str(exc).lower()

    container.remove.assert_called_once_with(force=True)

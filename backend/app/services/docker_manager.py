# ==========================================================
# DOCKER INSTANCE MANAGER
# ==========================================================
# Only the backend talks to Docker. The browser never receives
# Docker socket access or container-management credentials.
# ==========================================================

import io
import tarfile
from typing import Any

import docker
from docker.errors import DockerException, NotFound

CONTAINER_MEMORY = "256m"
CONTAINER_NANO_CPUS = 500_000_000
CONTAINER_PIDS_LIMIT = 128


class DockerManager:
    """Security-focused wrapper around the Docker SDK."""

    def __init__(self) -> None:
        try:
            self.client = docker.from_env()
            self.client.ping()
        except DockerException as exc:
            raise RuntimeError(
                "Docker is unavailable. Start Docker Desktop and retry."
            ) from exc

    @staticmethod
    def _flag_archive(flag: str) -> bytes:
        """Build an in-memory tar archive containing this instance's flag."""
        buffer = io.BytesIO()
        encoded_flag = (flag.strip() + "\n").encode("utf-8")
        info = tarfile.TarInfo("flag.txt")
        info.size = len(encoded_flag)
        info.mode = 0o444
        info.uid = 0
        info.gid = 0
        info.uname = "root"
        info.gname = "root"
        with tarfile.open(fileobj=buffer, mode="w") as archive:
            archive.addfile(info, io.BytesIO(encoded_flag))
        buffer.seek(0)
        return buffer.read()

    def create_instance(self, image: str, flag: str, labels: dict[str, str]) -> Any:
        """Create a restricted container and inject its unique flag."""
        container = self.client.containers.run(
            image=image,
            command=["sleep", "infinity"],
            detach=True,
            user="ctf",
            network_mode="none",
            mem_limit=CONTAINER_MEMORY,
            nano_cpus=CONTAINER_NANO_CPUS,
            pids_limit=CONTAINER_PIDS_LIMIT,
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],
            read_only=True,
            tmpfs={
                "/tmp": "rw,noexec,nosuid,size=32m",
                "/opt/ctf/.vault": "rw,noexec,nosuid,size=1m,mode=755",
            },
            labels=labels,
            restart_policy={"Name": "no"},
        )
        try:
            copied = container.put_archive(
                "/opt/ctf/.vault",
                self._flag_archive(flag),
            )
            if not copied:
                raise RuntimeError("Could not inject the per-instance flag.")
            return container
        except Exception:
            container.remove(force=True)
            raise

    def get_container(self, container_id: str) -> Any:
        return self.client.containers.get(container_id)

    def stop_instance(self, container_id: str) -> None:
        try:
            container = self.get_container(container_id)
            container.stop(timeout=3)
            container.remove(force=True)
        except NotFound:
            return

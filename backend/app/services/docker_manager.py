# ==========================================================
# DOCKER INSTANCE MANAGER
# ==========================================================
# Only the backend talks to Docker. The browser never receives
# Docker socket access or container-management credentials.
# ==========================================================

import base64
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
    def _encoded_flag(flag: str) -> str:
        """Encode the flag so it can be passed safely to a one-shot exec command."""
        return base64.b64encode(flag.strip().encode("utf-8")).decode("ascii")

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
            # The Docker archive API cannot write into a container whose rootfs
            # is read-only, even when the destination is a writable tmpfs mount.
            # Use a one-shot root exec to write only into the dedicated tmpfs.
            result = container.exec_run(
                [
                    "/bin/sh",
                    "-c",
                    "printf '%s' \"$1\" | base64 -d > /opt/ctf/.vault/flag.txt "
                    "&& chmod 0444 /opt/ctf/.vault/flag.txt",
                    "sh",
                    self._encoded_flag(flag),
                ],
                user="root",
            )
            if result.exit_code != 0:
                output = result.output.decode("utf-8", errors="replace") if result.output else ""
                raise RuntimeError(
                    "Could not inject the per-instance flag into the writable vault: "
                    + output[:300]
                )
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

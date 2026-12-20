
# ==========================================================
# CTF CHALLENGE: LINUX BASICS
# ==========================================================
# Creates a basic Linux environment for our first CTF test.
# Each participant will eventually receive their own
# container created from this image.
# ==========================================================

# Use Ubuntu as the base operating system.
FROM ubuntu:24.04

# Avoid interactive package installation prompts.
ENV DEBIAN_FRONTEND=noninteractive

# Install basic Linux investigation commands.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    bash \
    coreutils \
    findutils \
    grep \
    procps && \
    rm -rf /var/lib/apt/lists/*

# Create a normal, non-root participant account.
RUN useradd --create-home --shell /bin/bash ctf

# Create a hidden directory for the challenge flag.
RUN mkdir -p /opt/ctf/.vault

# Add a temporary prototype flag.
# We will replace this with unique per-instance flags later.
RUN printf 'CTF{prototype_flag_12345}\n' \
    > /opt/ctf/.vault/flag.txt

# Allow the participant to investigate and read the flag.
RUN chmod 755 /opt/ctf && \
    chmod 755 /opt/ctf/.vault && \
    chmod 644 /opt/ctf/.vault/flag.txt

# Give the participant a normal Linux working directory.
WORKDIR /home/ctf

# Run the challenge as an unprivileged user.
USER ctf

# Keep the container running while the participant investigates.
CMD ["sleep", "infinity"]

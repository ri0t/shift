"""
Module providing an asynchronous SSH server with a forwarder for interactive clients.

To run this program, the file ``ssh_host_key`` must exist with an SSH
private key in it to use as a server host key. An SSH host certificate
can optionally be provided in the file ``ssh_host_key-cert.pub``.
"""


import logging
import os
import subprocess
from typing import Optional

import asyncssh, bcrypt

logger = logging.getLogger(__name__)

passwords = {"guest": b""}


async def handle_client(process: asyncssh.SSHServerProcess) -> None:
    """
    Handle an incoming SSH connection by spawning a new Python process for the client.

    Args:
        process: The SSH server process object.
    """

    local_pty, local_tty = os.openpty()
    bc_proc = subprocess.Popen(
        ["uv", "run", "shift", "interactive"], shell=False, stdin=local_tty, stdout=local_tty, stderr=local_tty
    )
    logger.debug(f"process {bc_proc.pid} started")

    os.close(local_tty)

    await process.redirect(stdin=local_pty, stdout=os.dup(local_pty))
    await process.stdout.drain()
    process.exit(0)

    logger.debug(f"process {bc_proc.pid} exited with code {bc_proc.returncode}")


class MySSHServer(asyncssh.SSHServer):
    """
    Custom SSH server class.

    Attributes:
        None

    Methods:
        connection_made: Handle an incoming SSH connection.
        connection_lost: Handle an outgoing SSH connection closure.
        begin_auth: Check if authentication is required for a given username.
        password_auth_supported: Indicate support for password authentication.
        validate_password: Validate the provided password for a user.
    """

    def __init__(self):
        super().__init__()

    def connection_made(self, conn: asyncssh.SSHServerConnection) -> None:
        """
        Handle an incoming SSH connection.

        Args:
            conn: The SSH server connection object.
        """
        peername = conn.get_extra_info("peername")[0]
        logger.info(f"SSH connection received from {peername}.")

    def connection_lost(self, exc: Optional[Exception]) -> None:
        """
        Handle an outgoing SSH connection closure.
        Args:
            exc: The exception that caused the connection to close (optional).
        """
        if exc:
            logger.error("SSH connection error: " + str(exc))
        else:
            logger.info("SSH connection closed.")

    def begin_auth(self, username: str) -> bool:
        """
        Check if authentication is required for a given username.

        Args:
            username: The username to check.

        Returns:
            True if the user's password is empty or no auth is required.
        """
        # If the user's password is the empty string, no auth is required
        return passwords.get(username) != b""

    def password_auth_supported(self) -> bool:
        """
        Indicate support for password authentication.
        Returns:
            True
        """
        return True

    def validate_password(self, username: str, password: str) -> bool:
        """
        Validate the provided password for a user.

        Args:
            username: The username to check.
            password: The provided password.

        Returns:
            True if the password is valid for the given user; False otherwise.
        """
        if username not in passwords:
            return False
        pw = passwords[username]
        if not password and not pw:
            return True
        return bcrypt.checkpw(password.encode("utf-8"), pw)


async def start_server(interface, port) -> None:
    """
    Start the SSH server on a given interface and port.

    Args:
        interface: The interface to bind the server to.
        port: The port number to listen on.
    """

    await asyncssh.create_server(
        MySSHServer, interface, port, server_host_keys=["ssh_host_key"], process_factory=handle_client, encoding=None
    )

import logging

import asyncio, asyncssh, sys, bcrypt
from typing import List, cast, Optional

logger = logging.getLogger(__name__)

passwords = {
    'guest': b'',                # guest account with no password
    'user123': bcrypt.hashpw(b'secretpw', bcrypt.gensalt()),
}
class ChatClient:
    _clients: List['ChatClient'] = []

    def __init__(self, process: asyncssh.SSHServerProcess):
        self._process = process

    @classmethod
    async def handle_client(cls, process: asyncssh.SSHServerProcess):
        await cls(process).run(term_type="ansi")

    async def readline(self) -> str:
        line = await self._process.stdin.readline()
        return cast(str, line)

    def write(self, msg: str) -> None:
        self._process.stdout.write(msg)

    def broadcast(self, msg: str) -> None:
        for client in self._clients:
            if client != self:
                client.write(msg)

    async def run(self) -> None:
        self.write('Welcome to chat!\n\n')

        self.write('Enter your name: ')
        name = await self.readline().rstrip('\n')

        self.write(f'\n{len(self._clients)} other users are connected.\n\n')

        self._clients.append(self)
        self.broadcast(f'*** {name} has entered chat ***\n')

        try:
            async for line in self._process.stdin:
                self.broadcast(f'{name}: {line}')
        except asyncssh.BreakReceived:
            pass

        self.broadcast(f'*** {name} has left chat ***\n')
        self._clients.remove(self)


class MySSHServer(asyncssh.SSHServer):
    def connection_made(self, conn: asyncssh.SSHServerConnection) -> None:
        peername = conn.get_extra_info('peername')[0]
        print(f'SSH connection received from {peername}.')

    def connection_lost(self, exc: Optional[Exception]) -> None:
        if exc:
            print('SSH connection error: ' + str(exc), file=sys.stderr)
        else:
            print('SSH connection closed.')

    def begin_auth(self, username: str) -> bool:
        # If the user's password is the empty string, no auth is required
        return passwords.get(username) != b''

    def password_auth_supported(self) -> bool:
        return True

    def validate_password(self, username: str, password: str) -> bool:
        if username not in passwords:
            logger.info(f"Adding new user {username=}")
            passwords[username] = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            logger.info(f"Added new user with {password=}")
            return True
        pw = passwords[username]
        if not password and not pw:
            return True
        return bcrypt.checkpw(password.encode('utf-8'), pw)

async def start_server(address, port) -> None:
    await asyncssh.listen(address, port, server_host_keys=['ssh_host_key'],
                          #authorized_client_keys='ssh_user_ca',
                          process_factory=ChatClient.handle_client,
                          server_factory=MySSHServer)

def run_server(address, port):
    """Run the game server."""

    logger.debug("Starting server")
    loop = asyncio.new_event_loop()

    try:
        loop.run_until_complete(start_server(address, port))
    except (OSError, asyncssh.Error) as exc:
        sys.exit('Error starting server: ' + str(exc))

    loop.run_forever()


if __name__ == "__main__":
    run_server("0.0.0.0", 4242)
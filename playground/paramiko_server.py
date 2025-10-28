import paramiko
import socket
import threading
import os
import pty
import subprocess

class SSHServer(paramiko.ServerInterface):
    def __init__(self):
        self.event = threading.Event()

    def check_auth_password(self, username, password):
        if (username == 'user') and (password == 'pass'):
            return paramiko.AUTH_SUCCESSFUL
        return paramiko.AUTH_FAILED

    def get_allowed_auths(self, username):
        return 'password'

def handle_client(client_socket):
    transport = paramiko.Transport(client_socket)
    transport.add_server_key(paramiko.RSAKey.generate(2048))
    server = SSHServer()

    try:
        transport.start_server(server=server)
        channel = transport.accept(20)
        if channel is None:
            print("No channel")
            return

        # Create a pseudo-terminal
        pid, fd = pty.fork()
        if pid == 0:
            # Child process: run the curses application
            try:
                os.execvp('python3', ['c-game.py', 'interactive'])
            except Exception as e:
                print(f"EXEC exception: {e}")
        else:
            # Parent process: handle the channel
            while True:
                rlist, _, _ = select.select([channel, fd], [], [])
                for r in rlist:
                    if r == channel:
                        # Read from the SSH channel and write to the pty
                        data = channel.recv(1024)
                        if not data:
                            break
                        os.write(fd, data)
                    if r == fd:
                        # Read from the pty and write to the SSH channel
                        data = os.read(fd, 1024)
                        if not data:
                            break
                        channel.send(data)
    except Exception as e:
        print(f"Exception {e}")
    finally:
        transport.close()

def start_ssh_server(host='0.0.0.0', port=8022):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(5)
    print(f"[*] Listening on {host}:{port}")

    while True:
        client_socket, addr = server.accept()
        print(f"[*] Accepted connection from {addr}")
        client_handler = threading.Thread(target=handle_client, args=(client_socket,))
        client_handler.start()

if __name__ == "__main__":
    start_ssh_server()

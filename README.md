# SHIFT - SHell-based Interactive Fiction Toolkit

Build interactive adventures for the terminal.

An interactive fiction game engine written in Python.

## Beta

This is a rather early beta release. Please report bugs or problems 
you encounter!

## Compatible terminals

For the graphics to work, shift needs a rather capable terminal.
Currently the following terminals are known to work properly:
* apple terminal
* alacritty
* iterm
* konsole
* kitty
* xterm

Not so good (they only support blocky graphics):
* putty
* windows terminal

(Sorry, Windows folks! You might try with a Linux inside the WSL)

## Features

- text-based user interface with color
- graphics support via `term_image`
- playable online via SSH using `asyncssh` server
- tab completion via `prompt_toolkit`
- menus and other ui elements with `inquirer`
- quest system with conditions, rewards, and NPC interactions

## Installation

Most systems should be fine with uv:
```bash
uv sync
```

If you have Nix or NixOS with devenv installed, you can start by running:

```bash
devenv shell
```

## Usage

1. ~~Create a new game by running~~ Not yet!:

   ```bash
   uv run shift new <game_name>
   ```

2. ~~Edit the generated game files in the `games/<game_name>` directory.~~

### Run local interactive

3. Run the game immediately:

   ```bash
   uv run shift interactive
   ```

### Or: run via ssh

3. Generate a ssh host key:

   Every ssh server needs a private key, so please generate one. The server expects this 
   key to be where you start the server, so probably best do it in the repository root.
   

   ```bash
   ssh-keygen -t rsa -b 4096 -f ./ssh_host_key -N ""
   ```

4. Start the game server with:

   ```bash
   uv run shift serve
   ```
   You can change the port and listening ip with arguments to the `serve` command.
   Make sure the firewall is opened if you intend to listen on a public interface.
   The default listening address is `127.0.0.1:8022`.

5. Connect to the game using an SSH client, e.g.:

   ```
   ssh guest@localhost -p 8022
   ```

## License

Code: © 2025 by riot@c-base.org Apache License v2.0

See [LICENSE](LICENSE) for details.

Demo game data: © 2025 by riot@c-base.org & riskieee@c-base.org is licensed under CC BY-NC 4.0

See [LICENSE-ARTISTIC](LICENSE-ARTISTIC) for details.
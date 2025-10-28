{ pkgs, lib, config, inputs, ... }:

{
  # https://devenv.sh/basics/
  env = {
    GREET = "shift";
  };

  # https://devenv.sh/packages/
  packages = [
    pkgs.git
    pkgs.gettext
  ];

  # https://devenv.sh/scripts/
  scripts.hello.exec = "echo hello from $GREET";

  enterShell = ''
    hello
    git --version
  '';

  # https://devenv.sh/tests/
  enterTest = ''
    echo "Running $GREET test suite"
    pytest
  '';

  languages.python = {
    enable = true;
    package = pkgs.python313;
    uv = {
      enable = true;
      sync =  {
        enable = true;
        allExtras = true;
      };
    };
  };

  #services.mailpit.enable = true;

  #languages.javascript = {
  #  enable = true;
  #  npm.enable = true;
  #  npm.install.enable = true;
  #};

  # https://devenv.sh/services/
  # services.postgres.enable = true;

  # https://devenv.sh/pre-commit-hooks/
  # pre-commit.hooks.shellcheck.enable = true;

  # https://devenv.sh/processes/
  # processes.ping.exec = "ping example.com";

  # See full reference at https://devenv.sh/reference/options/
}

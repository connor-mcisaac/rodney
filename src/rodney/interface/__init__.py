from rodney.interface import cli, discord


INTERFACE_MAP = {
    "cli": cli.main,
    "discord": discord.main
}

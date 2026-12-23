import argparse


def parse_args():
    parser = argparse.ArgumentParser(
        prog="rodney",
        description="Local LLM agent"
    )
    parser.add_argument("-c", "--config", required=True, help="Path to toml file containing configuration")
    args = parser.parse_args()
    return args

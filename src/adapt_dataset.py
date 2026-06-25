import argparse

from dataset_adapters import ADAPTERS


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Adapt raw cybersecurity datasets into the standard event schema.")
    parser.add_argument("--adapter", choices=sorted(ADAPTERS), required=True, help="Dataset adapter to use.")
    parser.add_argument("--input", required=True, help="Path to the raw input dataset file.")
    parser.add_argument("--output", required=True, help="Path for the adapted output CSV.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    adapter = ADAPTERS[args.adapter]()
    adapter.run(args.input, args.output)


if __name__ == "__main__":
    main()

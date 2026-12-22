"""Offline demonstration; never calls an external provider."""
import argparse
from .router import Router, MockProvider, Request

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    args = parser.parse_args()
    router = Router(local=MockProvider())
    print(router.generate(Request(args.text)).text)
    print(router.usage)

if __name__ == "__main__":
    main()

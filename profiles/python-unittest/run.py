#!/usr/bin/env python3
"""Run Python tests and reject empty discovery."""
import argparse
import sys
import unittest

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", default="tests")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.discover(args.directory)
    if not suite.countTestCases():
        sys.exit("Nenhum teste Python encontrado.")
    sys.exit(0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1)

import argparse
import logging
import os
import re
from pathlib import Path

logging.basicConfig(
    format="%(message)s",
)
log = logging.getLogger(__name__)


def dir_type(dir_arg: str) -> str:
    if not os.path.exists(dir_arg):
        raise FileNotFoundError(dir_arg)
    if not os.path.isdir(dir_arg):
        raise NotADirectoryError(dir_arg)
    return dir_arg


def file_type(file_arg: str) -> str:
    if not os.path.exists(file_arg) or not os.path.isfile(file_arg):
        raise FileNotFoundError(file_arg)
    return file_arg


# Get all .md files in the current working directory
def get_targets(dir) -> set[str]:
    log.info(f"searching in {dir}")
    files = {p.name for p in Path(dir).glob("*.md")}
    log.info(f"found {len(files)} files")
    log.debug("\n".join(files))
    return files


def get_links(dir: str, files: list) -> set[str]:
    links = set()
    for f in files:
        with open(Path(dir) / f, "r", encoding="utf-8") as file:
            content = file.read()

            # Remove code blocks (triple backticks)
            content = re.sub(r"```.*?```", "", content, flags=re.DOTALL)

            # Remove inline code (single backticks)
            content = re.sub(r"`[^`]*`", "", content)

            # Find markdown links: [name](filename)
            #
            # Pattern: r'\[([^\]]+)\]\(([a-zA-Z0-9_-]+)\)'
            #
            # Breakdown:
            # \[           - Literal '[' (escaped because [] has special meaning in regex)
            # ([^\]]+)     - Capture group 1 (link name):
            #                [^\]]+ matches one or more characters that are NOT ']'
            #                ^ inside [] negates the character class
            # \]           - Literal ']'
            # \(           - Literal '(' (escaped)
            # ([a-zA-Z0-9_-]+) - Capture group 2 (filename):
            #                    Matches one or more alphanumeric characters, underscores, or hyphens
            #                    a-z: lowercase letters
            #                    A-Z: uppercase letters
            #                    0-9: digits
            #                    _-: underscore and hyphen
            # \)           - Literal ')'
            pattern = r"\[([^\]]+)\]\(([a-zA-Z0-9_-]+)\)"
            matches = re.findall(pattern, content)

            for name, filename in matches:
                links.add(filename + ".md")

    return links


def update_loglevel(verbose: int):
    logging.getLogger(__name__).setLevel(
        logging.INFO if verbose == 0 else logging.DEBUG
    )


def parse_args() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument(
        "-v", "--verbose", action="count", default=0, help="Increase verbosity"
    )
    ap.add_argument(
        "-d",
        "--dir",
        type=dir_type,
        default=os.getcwd(),
        help="specify a directory other than the current working directory in which to search",
    )
    ap.add_argument(
        "-r",
        "--root",
        type=file_type,
        help="consider a file to unlinked if it is not in the link closure of the root file (i.e., not reachable from the root via one or more link 'hops')",
    )
    return ap.parse_args()


def main():
    args = parse_args()

    update_loglevel(args.verbose)

    files = get_targets(args.dir)
    links = get_links(args.dir, files)
    log.info(f"found {len(links)} unique links")
    if args.root:
        raise NotImplementedError("depth-first search")
    unlinked: set[str] = set()
    for f in files:
        if f not in links:
            unlinked.add(f)
    log.info(f"found {len(unlinked)} unlinked files")
    print("\n".join(unlinked))


if __name__ == "__main__":
    main()

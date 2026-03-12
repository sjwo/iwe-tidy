import argparse
import os
from pathlib import Path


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
    return {p.name for p in Path(dir).glob("*.md")}


def get_links(files: list) -> set[str]:
    # stub
    return {str(x) for x in files}


def main():
    ap = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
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
    args = ap.parse_args()

    files = get_targets(args.dir)
    print(f"found {len(files)} files")
    links = get_links(files)
    print(f"found {len(links)} unique links")
    if args.root:
        raise NotImplementedError("depth-first search")
    unlinked: set[str] = set()
    for f in files:
        if f not in links:
            unlinked.append(f)
    print(f"found {len(unlinked)} unlinked files:")
    print(unlinked)


if __name__ == "__main__":
    main()

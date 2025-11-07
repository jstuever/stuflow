#!/usr/bin/env python3
import argparse
import json
import os

def filter_metadata(metadata, filters):

    for item in filters:

        keypair = item.split("=")
        if len(keypair) == 2:

            if not keypair[0] in metadata:
                return None

            value = metadata[keypair[0]]
            if type(value) == int:
                if value != int(keypair[1]):
                    return None
            elif type(value) == str:
                if value.lower().find(keypair[1].lower()) < 0:
                    return None
            else:
                return None

    return metadata

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--filter", action="append", type=str)
    parser.add_argument("path", type=str, nargs="?", default='data/session')

    args = parser.parse_args()

    subcommand_list(args)

def read_metadata(path):
    metatata = ''

    if not os.path.isfile(path):
        print("ERROR: not a file: " + path)
        return None

    with open(path, mode='r') as metadata_file:
       metadata = json.load(metadata_file)
       if len(metadata) != 1:
           return None

    return(metadata[0])

def read_sessions(path):
    metadata_files = []

    if not os.path.isdir(path):
        print("ERROR: not a directory: " + path)
        return None

    sessions = os.listdir(path)
    for session in sessions:

        item = os.path.join(path, session)
        if os.path.isdir(item):
            metadata_files.extend(read_sessions(item))
        elif item.endswith("-metadata.json"):
            metadata_files.append(item)

    return metadata_files

def subcommand_list(args):
    sessions = read_sessions(args.path)

    if sessions is None:
        exit(2)

    for session in sessions:
        metadata = read_metadata(session)

        if args.filter is not None:
            metadata = filter_metadata(metadata, args.filter)

        if metadata is not None:
            print(session)

if __name__ == "__main__":
    main()

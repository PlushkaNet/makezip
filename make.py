MODE_HIERARCHY = "hierarchy"
MODE_REMOVE = "remove"

import os
from sys import argv
from zipfile import ZipFile
from typing import Optional


okpath = os.path.abspath


# class that is using for renamable file paths
class filename:
    def __init__(self, origin: Optional[str] = None, new_name: Optional[str] = None):
        self.origin: Optional[str] = origin
        self.new_name: Optional[str] = new_name


    @staticmethod
    def __parse_line(line: str) -> list[str]:
        args: list[str] = []
        arg = ""
        dqo = False # dqo - "double quote opened"
        for i in line:
            if i == '"':
                dqo = not dqo
            else:
                if i.isspace() and not dqo:
                    args.append(arg)
                    arg = ""
                else:
                    arg += i
        if arg:
            if dqo:
                raise ValueError('closing <"> not found')
            else:
                args.append(arg)
        
        return args


    def parse(self, line: str):
        # parses filenames [origin file + new filename] from line

        # replacing all single quotes ('') symbols to double quotes ("")
        # to avoid difficulties with parsing in the future
        line = line.translate({"'":'"'})

        # trying to parse line using parser
        parts: list[str] = self.__parse_line(line)

        # checking that line has valid format (valid size)
        if len(parts) == 1 or len(parts) == 2: # its 1 or 2, not more or less
            # also removing trailing '\n' if it exists
            self.origin = parts[0].removesuffix('\n')
            if len(parts) == 2: # second check
                self.new_name = parts[1].removesuffix('\n')
        else: # fallbacks on ValueError
            raise ValueError("got inappropriate number of args")
        
        return self
        

def read_from_file(file: str):
    try:
        with open(file, 'r', encoding="utf-8") as f:
            lines = f.readlines()
    except:
        raise ValueError("file is missing or corrupted")

    hierarchy = [] # hierarhy
    remove = []
    mode = None # possible modes: hierarchy, remove

    line_i = 0 # line index
    for line in lines:
        line_i += 1
        if line.isspace(): continue
        if line.startswith('-'):
            mode = line.removeprefix('-').removesuffix('\n')
        elif mode == MODE_HIERARCHY:
            try:
                hierarchy.append(filename().parse(line))
            except ValueError as e:
                raise ValueError(f"failed to parse line {line_i}: {e}")
        elif mode == MODE_REMOVE:
            remove.append(line.removesuffix('\n'))

    return hierarchy, remove


# lists directory and returns list of [filename] objects
def lsdir(path: str) -> list[filename]:
    entries = os.listdir(path)
    hierarchy = []
    for i in entries:
        hierarchy.append(filename(os.path.join(path, i)))

    return hierarchy


# checks if path declared in [remove] list
def check(path: str, remove: list[str]):
    return os.path.basename(path) not in remove and okpath(path) not in remove


# zippes files on specified depth straightly
# this method allows file duplicating
def straight_process_level(compressor: ZipFile, remove: list[str], hierarchy: list[filename]):
    for i in hierarchy:
        if check(i.origin, remove):
            if os.path.isdir(i.origin):
                print(f"mkdir: {i.origin}")
                compressor.mkdir(i.origin)
                straight_process_level(compressor, remove, lsdir(i.origin))
            else:
                print(f"copy file: {i.origin}")
                compressor.write(i.origin, arcname=i.new_name)


# zippes files on specified depth
# this method doesn't allow file duplicating
def process_level(compressor: ZipFile, remove: list[str], hierarchy: list[filename]):
    directories = []
    for i in hierarchy:
        # checks if path or file name was not declared in [-remove] section
        if check(i.origin, remove):
            if os.path.isdir(i.origin):
                # scheduling directory for process it later
                # it is useful to avoid files duplicating
                # when they were renamed in the config
                directories.append(i.origin)
            else:
                print(f"copy file: {i.origin}")
                compressor.write(i.origin, arcname=i.new_name)
                # adding compressed file to "removed"
                # to avoid situations where files with same content duplicates
                # with different filenames
                remove.append(okpath(i.origin))
    
    for i in directories:
        print(f"mkdir: {i}")
        compressor.mkdir(i)
        process_level(compressor, remove, lsdir(i))


class CMDArgs:
    "class for all possible CMD settings"
    __slots__ = ["config", "out_name", "archive_method"]
    def __init__(self):
        # defaults
        self.config: str = "paths.config"
        self.out_name: str = "out.zip"
        self.archive_method: function = process_level


def main(args: CMDArgs):
    # main entry of the program (general logic)
    print(f"trying to read {args.config}")
    # tryes to parse config if that exists
    try:
        hierarchy, skip = read_from_file(args.config)
    except ValueError as e:
        print(f"error while parsing config:\n   {e}")
        return
    print("config successfully parsed, starting compressing")
    try:
        with ZipFile(args.out_name, 'w') as zipper:
            args.archive_method(zipper, skip, hierarchy)
    except Exception as e:
        print(f"error while compressing: {e}")


def from_template(specify: str, after: str):
    return f"invalid arguments:   " \
    f"you must specify {specify} after {after}" \
    "use --help command to see all possible arguments with examples"


help_message = """usage: makezip [args]
possible args are:
   -h, --help: shows this message
   -v, --version: prints software version
   -c [file], --config [file]: allows you to specify config
      example: makezip -c make.config
   -s, --straight, --allow-duplicates: give permission to use alternative
      archivating method that allows file 
   -n, --name: sets output file name"""


version = "1.0 release"


class Info(Exception): "simple empty class for info messages (not exceptions)"


def parse_cmd_args():
    args = CMDArgs()
    skip = False
    def _parse_next(i: int, emsg: str):
        nonlocal skip # allowing access to [skip] variable that was declared above
        if len(argv) > i+1:
            skip = True
            return argv[i+1]
        else:
            raise ValueError(emsg)
    for i in range(1, len(argv)): # skips first argument (program name)
        if argv[i] == "-c" or argv[i] == "--config":
            args.config = _parse_next(i, from_template("config path", "-c or --config"))
        elif argv[i] == "-n" or argv[i] == "--name":
            args.out_name = _parse_next(i, from_template("output archive name", "-n or --name"))
        elif argv[i] == "-s" or argv[i] == "--straight" or argv[i] == "--allow-dublicates":
            args.archive_method = straight_process_level
        elif argv[i] == "-h" or argv[i] == "--help": raise Info(help_message)
        elif argv[i] == "-v" or argv[i] == "--version": raise Info(version)
        elif skip: skip = False
        else: raise Info(f"unknown argument: {argv[i]}\n{help_message}")
    
    return args


def on_stratup():
    try:
        cmd_args: CMDArgs = parse_cmd_args()
    except (ValueError, Info) as e:
        print(e)
        return

    main(cmd_args)


if __name__ == "__main__": on_stratup()
import os
from pathlib import Path
import argparse
import sys

from mime import *

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Extact all files in a MIME file.')
    parser.add_argument('strings', metavar='path', type=str, nargs='+',
                        help='the path of a MIME file. ')

    parser.add_argument('-v', '--verbose', help='print the action in verbose', action = "count")
    parser.add_argument('-n', '--nadd_css', help="Don't add all css link in the html file. ", action = "store_false")
    parser.add_argument('-r','--recursive', help="Do an recursive operation if the input is a directory.", action="store_true")

    args = parser.parse_args(sys.argv[1:])

    mime_list = list()
    arg_list = list(args.strings)
    if args.verbose == None: args.verbose = 0

    if len(arg_list) == 0: exit(0)
    
    for i in arg_list:
        the_path = Path(i).absolute()
        if (the_path.name.endswith("*")) :
            if not (the_path.parent.exists()):
                print(f"Error : {i} file doesn't exists.")
                continue
            path_in_dir = list(the_path.parent.iterdir())
            arg_list.extend(path_in_dir)
            continue
        mime_list.append(Path(i).absolute())

    error_list =list()
    for p in mime_list:
        if args.verbose > 0: print("++  File :",p)
        if args.recursive == True and p.is_dir():
                if args.verbose > 0: print("The input is a directory, the content is added to the list of mimefile to extract.")
                mime_list.extend(list(p.iterdir()))
                continue
        try:
            m = MimeFile(p,args.verbose)
        except Exception as e:
            try:
                os.chdir(p.parent)
                os.rmdir(directory)
            except:
                print("Error :",e,":",p)
            print(str(p) , "\t","Error : ",e)
            continue
        m.extract_all()
        for i in m.childs:
            if i.get("Content-Type") == "text/html" and args.nadd_css :
                i.resolve_css([x for x in m.childs if x.get("Content-Type") == "text/css"])
                break
        os.chdir(p.parent)
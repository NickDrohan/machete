"""Download and audit Titan's BT4 training sources on the isolated worker."""
import argparse
from .sources import fetch

def main():
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=["fetch","audit","smoke"])
    p.add_argument("stage",choices=["t91","bt4"],nargs="?",default="t91")
    p.add_argument("--workers",type=int,default=4)
    p.add_argument("--limit",type=int,default=None,help="Use a prefix of T80 BT4 files")
    args=p.parse_args()
    if args.command=="fetch":
        fetch(args.stage,args.workers,args.limit)
    else:
        from .audit import audit,smoke
        if args.command=="audit":
            audit(args.stage,args.workers,args.limit)
        else:
            smoke()

if __name__=="__main__":
    main()
else:
    from .stream import Stream

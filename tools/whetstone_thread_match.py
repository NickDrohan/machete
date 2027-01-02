"""Paired, sequential 256-vs-32 UCI clock screen with replayable PGN."""
import argparse, json, os, random, time
from pathlib import Path
import chess, chess.engine, chess.pgn

p=argparse.ArgumentParser()
p.add_argument('--engine',required=True);p.add_argument('--network',required=True)
p.add_argument('--output',required=True);p.add_argument('--base',type=float,default=180)
p.add_argument('--inc',type=float,default=2);p.add_argument('--groups',type=int,default=4)
args=p.parse_args();out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
lines=[
 'e2e4 e7e5 g1f3 b8c6 f1b5 a7a6',
 'd2d4 d7d5 c2c4 e7e6 b1c3 g8f6',
 'e2e4 c7c5 g1f3 d7d6 d2d4 c5d4',
 'd2d4 g8f6 c2c4 g7g6 b1c3 f8g7',
]
if not 1<=args.groups<=len(lines):raise ValueError('groups must be 1..4')
schedule=[(i,color) for i in range(args.groups) for color in (True,False)]
random.Random(20270102).shuffle(schedule)
manifest={'base_seconds':args.base,'increment_seconds':args.inc,'groups':args.groups,'schedule':schedule,'openings':lines[:args.groups],'threads':[256,32],'hash_mib':256,'ponder':False,'adjudication':'automatic chess rules only; no optional claims','ply_cap':300,'opening_history':'constructed legal prefixes; historical overlap unknown'}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
engines={};results=[]
try:
    for n in (256,32):
        e=chess.engine.SimpleEngine.popen_uci(args.engine,timeout=15)
        engines[n]=e
        e.configure({'Threads':n,'Hash':256,'EvalFile':args.network})
    for game_num,(idx,white256) in enumerate(schedule,1):
        board=chess.Board()
        for move in lines[idx].split():board.push_uci(move)
        g=chess.pgn.Game.from_board(board)
        g.headers['Event']='Whetstone thread allocation screen'
        g.headers['Round']=str(game_num)
        g.headers['White']='Whetstone-256' if white256 else 'Whetstone-32'
        g.headers['Black']='Whetstone-32' if white256 else 'Whetstone-256'
        g.headers['TimeControl']=f'{args.base}+{args.inc}'
        node=g.end();remaining={chess.WHITE:args.base,chess.BLACK:args.base}
        game_id=object(); started=time.monotonic(); reason=''; result='*'
        for ply in range(300):
            outcome=board.outcome(claim_draw=False)
            if outcome:
                result=outcome.result();reason=outcome.termination.name;break
            side=board.turn; thread_count=256 if side==white256 else 32
            limit=chess.engine.Limit(white_clock=max(0,remaining[chess.WHITE]),black_clock=max(0,remaining[chess.BLACK]),white_inc=args.inc,black_inc=args.inc)
            t=time.monotonic();play=engines[thread_count].play(board,limit,game=game_id,info=chess.engine.INFO_ALL)
            elapsed=time.monotonic()-t;remaining[side]-=elapsed
            if remaining[side]<0:
                result='1/2-1/2' if board.has_insufficient_material(not side) else ('0-1' if side else '1-0')
                reason='flag';break
            if play.move is None or play.move not in board.legal_moves:raise RuntimeError(('illegal or missing move',board.fen(),str(play.move)))
            remaining[side]+=args.inc
            move=play.move;board.push(move);node=node.add_variation(move);node.set_clock(remaining[side])
            info=play.info
            with (out/'moves.jsonl').open('a',encoding='utf-8') as f:
                f.write(json.dumps({'game':game_num,'ply':board.ply(),'threads':thread_count,'move':move.uci(),'elapsed':elapsed,'remaining':remaining[side],'depth':info.get('depth'),'nodes':info.get('nodes'),'nps':info.get('nps')})+'\n')
        else:
            outcome=board.outcome(claim_draw=False)
            if outcome:
                result=outcome.result();reason=outcome.termination.name
            else:reason='ply_cap_unscored'
        g.headers['Result']=result;g.headers['Termination']=reason
        with (out/'games.pgn').open('a',encoding='utf-8') as f:print(g,file=f,end='\n\n')
        row={'game':game_num,'opening':idx,'white256':white256,'result':result,'reason':reason,'duration':time.monotonic()-started,'final_fen':board.fen()}
        results.append(row)
        with (out/'games.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
        print(json.dumps(row),flush=True)
finally:
    for e in engines.values():
        try:e.quit()
        except Exception:e.close()

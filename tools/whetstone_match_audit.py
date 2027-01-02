"""Independent rules, schedule and recorded-clock audit for thread-match PGN."""
import json, math, sys
from pathlib import Path
import chess, chess.pgn

if len(sys.argv)!=2:raise SystemExit('usage: python3 audit.py OUTPUT_DIR')
d=Path(sys.argv[1]);manifest=json.loads((d/'manifest.json').read_text())
rows=[json.loads(x) for x in (d/'games.jsonl').read_text().splitlines()]
moves=[json.loads(x) for x in (d/'moves.jsonl').read_text().splitlines()]
flags=[];out=[]
with (d/'games.pgn').open(encoding='utf-8') as f:
    for i,row in enumerate(rows):
        g=chess.pgn.read_game(f)
        if g is None or g.errors:raise AssertionError(('PGN parse',i,g.errors if g else None))
        expected_group,expected_white=manifest['schedule'][i]
        assert (row['opening'],row['white256'])==(expected_group,expected_white)
        assert row['game']==i+1 and g.headers['Result']==row['result']
        assert g.headers['White']==('Whetstone-256' if expected_white else 'Whetstone-32')
        assert g.headers['Black']==('Whetstone-32' if expected_white else 'Whetstone-256')
        prefix=manifest['openings'][expected_group].split(); b=g.board(); played=[]
        for m in g.mainline_moves():
            assert m in b.legal_moves
            b.push(m);played.append(m.uci())
        assert played[:len(prefix)]==prefix
        game_moves=[x for x in moves if x['game']==i+1]
        assert played[len(prefix):]==[x['move'] for x in game_moves]
        assert b.fen()==row['final_fen']
        clocks={chess.WHITE:manifest['base_seconds'],chess.BLACK:manifest['base_seconds']}
        for j,m in enumerate(game_moves):
            side=(len(prefix)+j)%2==0
            expect_thread=256 if side==expected_white else 32
            assert m['threads']==expect_thread and m['ply']==len(prefix)+j+1
            assert m['elapsed']>=0 and clocks[side]>=m['elapsed']
            clocks[side]=clocks[side]-m['elapsed']+manifest['increment_seconds']
            assert math.isclose(m['remaining'],clocks[side],abs_tol=1e-6)
        outcome=b.outcome(claim_draw=False)
        if row['reason']=='ply_cap_unscored':assert row['result']=='*' and outcome is None and len(game_moves)==manifest['ply_cap']
        elif row['reason']=='flag':flags.append(i+1)
        else:
            assert outcome is not None and outcome.result()==row['result'] and outcome.termination.name==row['reason']
        out.append({'game':i+1,'result':row['result'],'reason':row['reason'],'moves':len(game_moves)})
    assert chess.pgn.read_game(f) is None
if len(rows)!=len(manifest['schedule']):print('INCOMPLETE SCHEDULE',len(rows),'of',len(manifest['schedule']))
print(json.dumps({'validated':out,'recorded_clocks':'passed','flag_events_not_independently_recorded':flags,'unconsumed_incomplete_game_moves':len([x for x in moves if x['game']>len(rows)])},indent=2))

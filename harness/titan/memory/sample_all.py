from trace24 import Engine,games,Path,json,np
p=Engine("boards")
profile=json.loads(Path("profile.json").read_text())
for g,game in enumerate(games):
    with Path(f"board-{g}.bin").open("wb") as out:
        for i,fen in enumerate(game):
            Path("probe.bin").unlink(missing_ok=True)
            r,_=p.search(fen,i==0,40000)
            b=Path("probe.bin").read_bytes()
            n,t,m,f,c=map(int,np.frombuffer(b,'<i8',5))
            expected=next(x for x in profile if x['key']==f'warm-{g}-{i}')
            assert (n,t,m,f,c)==tuple(expected[k] for k in ('evals','rows','misses','refresh','carries')),(g,i,n,t,m,f,c,expected)
            assert len(b)==40+104*f
            out.write(b[40:])
    if g<2:
        with Path(f"cold-{g}.snap").open("wb") as out:
            for fen in game:
                p.search(fen,True,40000)
                out.write(Path("probe.bin").read_bytes()[40:])
    print(g,flush=True)
p.close()

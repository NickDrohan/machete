"""Run on a farm builder from a fresh scratch folder beside r6build/."""
import sys, shutil, subprocess
from pathlib import Path
def specialize(text, size):
    # Inject a fixed-count path, keeping the original vector readout and
    # saturation sequence verbatim. Per-half selection, no assumption the
    # two halves have the same number of rows.
    for isa in ['avx2','avx512']:
        for kind in ['score','only']:
            pos=text.index('pub fun refresh_'+kind+'_pair_'+isa+'(')
            start=text.index('        1:\n',pos)
            loads=text[text.index('\n',start)+1:text.index('            mov rax, [rsi + 16]',start)]
            assert loads.count('vmovdqu') in (8,16)
            body=text[text.index('        7:\n',start)+11:text.index('            jne 1b',start)]
            step=256 if isa=='avx2' else 1024
            assert f'add r10, {step}' in body and 'cmp r10, 4096' in body
            pre=['mov rax, [rsi + 24]', f'cmp rax, {size}', 'jne 1f',
                 'mov rax, [rsi + 40]', f'cmp rax, {size}', 'jne 1f',
                 'mov rax, [rsi + 16]', 'mov r11, [rsi + 32]']
            if size==2:
                pre+=['mov rdi, [rax + 8]', 'mov r8, [r11 + 8]']
            pre+=['mov rax, [rax]','mov r11, [r11]']
            code=''.join('            '+line+'\n' for line in pre)+'        11:\n'+loads
            regs=['rax','r11'] if size==1 else ['rax','rdi','r11','r8']
            for reg in regs:
                for line in loads.splitlines():
                    v=line.split()[1].strip(',')
                    op='vpaddw' if reg in ('rax','rdi') else 'vpsubw'
                    code+=f'            {op} {v}, {v}, '+line.split(', ')[1].replace('rcx',reg)+'\n'
            for reg in regs:
                code+=f'            add {reg}, {step}\n'
            code+=body+'            jne 11b\n            jmp 12f\n'
            end=text.index('            add rsi, 56',start)
            text=text[:start]+code+text[start:end]+'        12:\n'+text[end:]
    return text
for name in sys.argv[1:]:
    folder=Path(name)
    folder.mkdir()
    src=folder/'src'
    shutil.copytree('released/src' if name=='release' else '../r6build/src',src)
    shutil.copytree('../r6build/dep',folder/'dep')
    shutil.copyfile('released/mach.toml' if name=='release' else '../r6build/mach.toml',folder/'mach.toml')
    u=src/'uci.mach'
    needle='    var spelled: [6]u8;'
    s=u.read_text()
    assert s.splitlines().count(needle)==1 and 'smp.think(?ENGINE' in s.split(needle)[0]
    u.write_text(s.replace(needle,'    print.printlnf("info nodes {}", ENGINE.nodes);\n'+needle))
    if name in ('one','two'):
        f=src/'fused.mach'
        f.write_text(specialize(f.read_text(),1 if name=='one' else 2))
    for host,ext in [('darwin-x86_64',''),('windows-x86_64','.exe')]:
        with open(name+ext+'.build','w') as log:
            subprocess.run(['mach','build','.','-a','machete','-p','release','-t',host],cwd=folder,stdout=log,stderr=subprocess.STDOUT,check=True)
        shutil.copy2(folder/'out'/host/'release/bin'/('machete'+ext),'diag-'+name+ext)
        print(name,host,flush=True)

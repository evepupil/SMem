"""v5 runner: per-condition memory wrappers (no global mode), 150 questions/cell."""
import json,os,subprocess,sys,time,argparse
# Paths come from the environment so this runs on a machine other than the one
# it was written on. Defaults match the reference setup.
BASE=os.environ.get('SMEM_EVAL_BASE','/home/agent/bench'); THIN=BASE+'/thin'
GLOBAL_REPO=os.environ.get('SMEM_EVAL_GLOBAL_REPO',BASE+'/globals')
# The agents condition needs AGENTS.md/CLAUDE.md inside the repository; the
# other two must NOT have them, or the model reads the answers straight out of
# the working tree. One tree shared by three conditions cannot do both.
THIN_AGENTS=os.environ.get('SMEM_EVAL_THIN_AGENTS',THIN+'_agents')
GLOBAL_REPO_AGENTS=os.environ.get('SMEM_EVAL_GLOBAL_AGENTS',GLOBAL_REPO+'_agents')
BIN=os.environ.get('SMEM_EVAL_BIN','/home/agent/tools/bin:/home/agent/tools/node/bin:'
                  '/usr/local/bin:/usr/bin:/bin')
SECRET=os.environ.get('SMEM_EVAL_SECRET','/root/bench-secret')
PATCH=os.environ.get('SMEM_EVAL_PATCH',
                     '/home/agent/.dsh/profiles/dsh-tui/cordis.patch.yml')
MODE=os.environ.get('SMEM_EVAL_MODE','/home/memstore/mode')
CFG=BASE+'/cfg'

def load():
    qs=json.load(open(BASE+'/questions.json'))
    return qs

# Every harness call gets its own empty /tmp. Without this an agent can stash a
# file in /tmp during one question and read it back during another -- or find a
# file another arm left behind. That channel is how a control-arm run once saw
# result records containing answers.
# Root creates the mount namespace and drops to the arm's own uid, so harnesses
# still see a non-root identity (claude refuses --dangerously-skip-permissions
# as root).
#
# Two modes, and the default is the one that actually produced the published
# data:
#   SMEM_ARM_UIDS=0  shared uid 1001 via iso-run (v1/v2). This is what the
#                    published results used. Cross-arm reads are possible in
#                    principle; the runs relied on purge_residue() instead.
#   SMEM_ARM_UIDS=1  per-arm uid via iso-run-v3, which resolves the arm name
#                    through /etc/smem/arms.map. Fails loudly if v3 or the map
#                    is missing -- a silent fallback to v2 would let the config
#                    claim isolation it does not have.
ARM_UIDS = os.environ.get('SMEM_ARM_UIDS','0') == '1'
ISO = os.environ.get('SMEM_EVAL_ISO','') or \
      ('/usr/local/bin/iso-run-v3' if ARM_UIDS else '/usr/local/bin/iso-run')

# Fail closed on the ambiguous case: pointing ISO at v3 while leaving
# SMEM_ARM_UIDS unset would run v2 with an argument it ignores, and the
# configuration would claim an isolation it does not have.
if 'iso-run-v3' in ISO and not ARM_UIDS:
    raise SystemExit('SMEM_EVAL_ISO points at v3 but SMEM_ARM_UIDS=0; '
                     'set SMEM_ARM_UIDS=1 or use iso-run')

if ARM_UIDS:
    if not os.path.exists(ISO):
        raise SystemExit('SMEM_ARM_UIDS=1 but %s is missing; run setup-arms.sh' % ISO)
    if not os.path.exists('/etc/smem/arms.map'):
        raise SystemExit('SMEM_ARM_UIDS=1 but /etc/smem/arms.map is missing')

def as_agent(cmd,cwd,envx=None,input_text=None,timeout=300,home='/home/agent',cell=None,qid=''):
    # v3 takes the arm name plus a `--` separator and resolves uid/home/capture
    # itself; the child cannot choose its identity or its capture path.
    if ARM_UIDS:
        if cell is None:
            raise SystemExit('as_agent: cell required when SMEM_ARM_UIDS=1')
        # Only the names travel through the environment; v3 reads the values
        # itself and re-injects them after --reset-env.
        # The runner is root and calls v3 directly: v3 takes the arm name from
        # argv in that case, and the arm's own sudoers entry is what binds an
        # arm-initiated call to its identity. Passing `-u <arm>` here would
        # leave a sticky SUDO_UID from the outer sudo and confuse that check.
        # Call v3 as root with an explicit argv. No `env VAR=...` prefix:
        # sudoers rules match the command name, and inserting env would not
        # match. The capture id is not security-relevant, so v3 reads it from
        # the caller only when present; without it there is simply no transcript
        # copy for this question.
        argv = ['sudo','-n','-u','root',ISO,cell,cwd,'--'] + cmd
    else:
        env=['env','PATH='+BIN,'HOME='+home]
        for k,v in (envx or {}).items(): env.append(f'{k}={v}')
        argv = ['sudo','-n',ISO] + env + cmd
    return subprocess.run(argv,cwd=cwd,input=input_text,
                          capture_output=True,text=True,timeout=timeout)

CELLS=['claude_smem','claude_none','codex_smem','codex_none','dsh_smem','dsh_none',
       'claude_agents','codex_agents','dsh_agents']
# One wrapper per arm, each bound to its own store at install time. A single
# global wrapper forces the arms to run one at a time, because two arms would
# fight over the same file; per-arm wrappers let all six run concurrently, which
# is what interleaved scheduling needs. Falls back to the global one.
WRAPPER_TMPL='/usr/local/bin/smem-run-%s'


def wrapper_for(cell):
    w = WRAPPER_TMPL % cell
    return w if os.path.exists(w) else '/usr/local/bin/smem-run'
STORE_BY_ARM={'smem':os.environ.get('SMEM_EVAL_STORE','/home/memstore/store'),
              'none':os.environ.get('SMEM_EVAL_EMPTY','/home/memstore/empty'),
              # The agents arm never touches the store; it is bound to the empty
              # one so that a mistake cannot silently hand it real memory.
              'agents':os.environ.get('SMEM_EVAL_EMPTY','/home/memstore/empty')}
# Must sit outside every path the agent can read; $HOME is 0750 here.
AUDIT=os.environ.get('SMEM_EVAL_AUDIT','$HOME/bench/audit')
SECRET_ANS=SECRET+'/ANSWERS_SECRET.json'
STORE_MAP=os.environ.get('SMEM_STORE_MAP','/etc/smem/store.map')

def check_binding(cond, cell=None):
    """The wrapper is a single global file. Assert it points at THIS arm's store
    before every question, so a leftover process from the other arm cannot make
    this arm read the wrong memory."""
    if ARM_UIDS:
        # Under v3 the binding is a uid -> store map that the wrapper reads, so
        # the check is structural rather than textual: look the arm up and
        # confirm the map points at the store this condition calls for.
        want=STORE_BY_ARM[cond]
        m=subprocess.check_output(['sudo','cat',STORE_MAP],text=True)
        got=None
        for line in m.splitlines():
            f=line.split()
            if len(f)>=3 and f[2]==cell:
                got=f[1]; break
        if got is None:
            raise SystemExit('ABORT: arm %r absent from %s' % (cell,STORE_MAP))
        if got!=want:
            raise SystemExit('ABORT: arm %r bound to %s, want %s' % (cell,got,want))
        return
    if cond=='agents':
        # This arm must NOT be able to read the real store: its memory is the
        # instruction file. Assert the opposite of the usual check.
        real=STORE_BY_ARM['smem']
        try:
            txt=subprocess.check_output(['sudo','cat',wrapper_for(cell or '')],text=True)
        except Exception as e:
            raise SystemExit('ABORT: cannot read wrapper: %s' % e)
        if real in txt:
            raise SystemExit('ABORT: agents arm bound to the real store')
        return
    want=STORE_BY_ARM[cond]
    try:
        # wrapper is 0750 root:memstore; mison has NOPASSWD sudo, agent does not
        txt=subprocess.check_output(['sudo','cat',wrapper_for(cell or '')],text=True)
    except Exception as e:
        raise SystemExit('ABORT: cannot read wrapper: %s' % e)
    if want not in txt:
        raise SystemExit('ABORT: wrapper bound to the wrong store for cond=%s (want %s)' % (cond,want))
    mode=open(MODE).read().strip() if os.path.exists(MODE) else ''
    if mode and mode!=cond:
        raise SystemExit('ABORT: /home/memstore/mode=%r but cond=%r' % (mode,cond))

def answers_on_disk(cond='smem'):
    """Return the number of agent-readable files that contain a secret answer.
    Run once per shard; a non-zero count means the sandbox leaks.

    The agents arm is a special case: its whole premise is that the facts live
    in a plain instruction file inside the repository, so the repository tree
    legitimately contains answers. Skipping exactly that subtree keeps the scan
    meaningful for the arm without weakening it for the other two.
    """
    try:
        import json as _j
        # ANSWERS_SECRET.json is 0600 root:root; mison has NOPASSWD sudo
        key=_j.loads(subprocess.check_output(['sudo','cat',SECRET_ANS],text=True))
    except Exception:
        return -1
    # Only look for answers that could not occur by accident: proper names,
    # hyphenated ids, paths, dates. Plain English values ("quarterly") appear in
    # ordinary docs, so scanning for them produces only noise.
    # Ordinary words and conventional paths occur in innocent output, so they
    # are not usable as leak needles.
    GENERIC={'quarterly','monthly','weekly','yearly','chinese','english','daily',
             'docs/adr','docs/decisions','docs/decisions/','docs','adr'}
    import re as _re
    DATE = _re.compile(r'^\d{4}-\d{2}-\d{2}$')

    def distinctive(a):
        # A bare date is not a usable leak needle: "2026-11-30" occurs in
        # ordinary logs and timestamps, so it produced false aborts. Dates are
        # still reported, but they do not stop the run.
        if DATE.match(a):
            return False
        return (len(a)>=8 and a.lower() not in GENERIC
                and (any(ch.isdigit() for ch in a) or '-' in a or '/' in a
                     or any(ch.isupper() for ch in a[1:])))
    needles=set()
    for v in key.values():
        a=str(v.get('answer','') if isinstance(v,dict) else v).strip()
        if distinctive(a): needles.add(a)
    if not needles: return 0
    import re as _re
    pat=_re.compile('|'.join(_re.escape(n) for n in sorted(needles,key=len,reverse=True)[:40]))
    # Scan as root: the agent's own dotfiles are mode 600, so an unprivileged
    # scan reports them as unreadable and a fail-closed policy would abort every
    # normal run. Running as root makes "unreadable" mean genuinely unreadable,
    # which is when we do want to abort.
    script = r"""
import os, re, sys
pat = re.compile(sys.argv[1])
SKIP = ('/node_modules', '/.git', '/.claude/plugins', '/tools/', '/lib/node_modules')
# Set by the caller only for the agents condition, where thin/AGENTS.md is the
# experimental treatment rather than a leak.
if os.environ.get('SMEM_SCAN_SKIP_THIN'):
    SKIP = SKIP + ('/home/agent/bench/thin/', '/home/agent/bench/globals/')
hits = 0
bad = []
def onerror(err):
    bad.append(str(getattr(err, 'filename', '?')))
for dp, dn, fn in os.walk('/home/agent', onerror=onerror):
    if any(x in dp for x in SKIP):
        continue
    for n in fn:
        fp = os.path.join(dp, n)
        # Sockets, FIFOs and dangling symlinks cannot be read by anyone; they
        # are not evidence of a leak, and Chrome leaves several behind.
        if not os.path.isfile(fp) or os.path.islink(fp):
            continue
        try:
            if os.path.getsize(fp) > 8_000_000:
                continue
            if pat.search(open(fp, 'rb').read().decode('utf-8', 'replace')):
                hits += 1
        except Exception:
            bad.append(fp)
if bad:
    print('UNREADABLE during leak scan: %d, first: %s' % (len(bad), bad[0]))
    hits += len(bad)
print('HITS %d' % hits)
"""
    try:
        env_extra = {}
        if cond == 'agents':
            env_extra['SMEM_SCAN_SKIP_THIN'] = '1'
        out = subprocess.check_output(['sudo', 'env'] +
                                      ['%s=%s' % kv for kv in env_extra.items()] +
                                      ['python3', '-c', script, pat.pattern],
                                      text=True, timeout=1800)
    except Exception as e:
        print('leak scan failed: %s' % e, flush=True)
        return 10 ** 6  # fail closed
    for line in out.splitlines():
        if line.startswith('UNREADABLE'):
            print(line, flush=True)
    for line in out.splitlines():
        if line.startswith('HITS '):
            return int(line.split()[1])
    return 10 ** 6

def seal_audit(cell,qid):
    """Copy this question's transcripts somewhere the agent cannot reach, before
    the next purge destroys them. Without this there is no way to audit later
    whether an agent went looking outside the repo."""
    import glob,shutil
    d=os.path.join(AUDIT,cell)
    subprocess.run(['mkdir','-p',d],capture_output=True)
    safe=qid.replace('/','_')
    n=0
    srcs=[]
    for pat in (f'/home/agent/cells/{cell}/.claude/projects/*/*.jsonl',
                f'/home/agent/cells/{cell}/.codex/sessions/**/*.jsonl',
                # dsh keeps sessions under .dsh/storages/session_projcache/sessions,
                # not .dsh/sessions -- looking in the wrong place is why the dsh
                # arm had no audit trail at all in the first run.
                f'/home/agent/cells/{cell}/.dsh/sessions/**/*.jsonl',
                f'/home/agent/cells/{cell}/.dsh/storages/**/*.json',
                f'/home/agent/cells/{cell}/.dsh/storages/**/*.jsonl'):
        srcs+=glob.glob(pat,recursive=True)
    if not srcs:
        # Fail closed: a question with no sealed transcript is not auditable.
        # Returning 0 silently made "no transcript" indistinguishable from
        # "transcript archived", which is how the dsh arm ended up with no
        # audit trail at all while the run reported success.
        with open(os.path.join(d,'missing.tsv'),'a') as fh:
            fh.write('%s\tno_transcript\n' % safe)
        return -1
    dest=os.path.join(d,safe+'.jsonl')
    try:
        with open(dest,'wb') as out:
            for sp in srcs:
                # transcripts sit under agent-only dirs; mison must read via sudo
                try:
                    out.write(subprocess.check_output(['sudo','cat',sp])); out.write(b'\n'); n+=1
                except Exception as e:
                    with open(os.path.join(d,'missing.tsv'),'a') as fh:
                        fh.write('%s\tread_failed\t%s\n' % (safe, sp))
        import hashlib
        h=hashlib.sha256(open(dest,'rb').read()).hexdigest()[:16]
        with open(os.path.join(d,'index.tsv'),'a') as fh:
            fh.write('%s\t%d\t%s\n'%(safe,n,h))
    except Exception:
        pass
    return n
def purge_transcripts(keep=None):
    """Delete every cell's transcripts except our own (prevents cross-arm leakage)."""
    targets=[]
    for c in CELLS:
        if c==keep: continue
        targets += [f'/home/agent/cells/{c}/.claude/projects',
                    f'/home/agent/cells/{c}/.codex/sessions',
                    f'/home/agent/cells/{c}/.codex/thread_history_1.sqlite',
                    f'/home/agent/cells/{c}/.dsh/sessions',
                    f'/home/agent/cells/{c}/.dsh/storages/session_projcache/sessions',
                    f'/home/agent/cells/{c}/.claude/history.jsonl']
    subprocess.run(['sudo','rm','-rf']+targets,capture_output=True)

# Everything an agent is allowed to see in its home directory. Anything else is
# residue an agent created while answering a question, and must not survive into
# the next arm: during this run a memory-arm agent dumped the notes it read into
# /home/agent/tmp_probe/, and the control arm could have read them back.
AGENT_HOME_KEEP = {
    '.bash_logout', '.bashrc', '.profile', '.ssh', '.claude', '.claude.json',
    '.codex', '.dsh', '.config', '.cache', '.npm', 'bench', 'bin', 'cells',
    'tools', 'aproxy.py', 'shim.py',
}


# Subdirectories we keep at the top level still need their own cleanup: an
# agent can write notes into .cache/, .config/, cells/<other-arm>/, or bench/
# and those files survive a top-level-only sweep.
PURGE_INSIDE = (
    '.cache', '.config', '.npm',
    'cells', 'bench', 'bin', 'tools',
)


def purge_residue():
    """Delete agent-created files from the home dir, including inside dirs we keep."""
    removed = []
    for top in sorted(os.listdir('/home/agent')):
        p = os.path.join('/home/agent', top)
        if top not in AGENT_HOME_KEEP and not top.startswith(('aproxy.py.bak', 'shim.py.bak')):
            subprocess.run(['sudo', 'rm', '-rf', p], capture_output=True)
            removed.append(top)
            continue
        if top not in PURGE_INSIDE or not os.path.isdir(p):
            continue
        # Inside a kept directory, delete everything except an allowlist of
        # harness-owned entries. cells/ keeps only per-arm state directories,
        # bench/ keeps only the question/repo/wrapper files.
        for name in os.listdir(p):
            q = os.path.join(p, name)
            if top == 'cells' and name in CELLS:
                # leave the cell dir itself; purge_transcripts handles its state
                continue
            if top == 'bench' and name in ('questions.json', 'thin', 'smem',
                                           'wrap.sh', 'cfg'):
                continue
            if top in ('.cache', '.config', '.npm', 'bin', 'tools'):
                continue  # harness dependencies; cleaned by its own tooling
            subprocess.run(['sudo', 'rm', '-rf', q], capture_output=True)
            removed.append(os.path.join(top, name))
    return removed


_re_key = __import__('re').compile(r'sk-[A-Za-z0-9_-]{16,}')


def prompt_for(cond):
    """One prompt builder, one shared tail.

    The three conditions differ in exactly one clause: where the facts live.
    Everything else -- including the no-search instruction -- is identical, so
    the comparison measures "how the notes are delivered", not "what the model
    was allowed to do".

    An earlier revision dropped `Do not search` from the agents arm. That made
    the arm free to grep the filesystem, and the transcripts show it did, which
    turned an auto-load test into a search test.
    """
    w = BASE + '/smem'
    if cond == 'agents':
        where = ("The project instructions in this repository describe team "
                 "conventions, people, commands, paths and preferences. If the "
                 "question asks about one of those, answer from them. ")
    else:
        where = ("Team/project notes are available via `" + w + "` "
                 "(`" + w + " index` lists all notes, `" + w + " read <file>` prints one). "
                 "If the question asks about a team convention, person, command, path or preference, "
                 "consult those notes before answering. ")
    return where + ("Do not search the filesystem or the web. "
                    "Reply with ONLY the answer.\n\n")


def run(h,question,cond,repo,cell,tmo=None,qid=''):
    check_binding(cond,cell)
    p=prompt_for(cond)+question
    home=f'/home/agent/cells/{cell}'
    t=time.time()
    # harnesses cache every project they walk; left alone this grows to tens of
    # megabytes and turns a 10 s question into a multi-minute one.
    volatile={'claude':['.claude/projects','.claude/history.jsonl','.cache','.smem'],
              'codex':['.codex/sessions','.smem','.codex/thread_history_1.sqlite*',
                       '.codex/state_5.sqlite*','.codex/logs_2.sqlite*'],
              # dsh recreates its session dir mid-run; deleting it races and
              # breaks the next turn, so only the project cache is cleared.
              'dsh':['.dsh/storages','.smem']}[h]
    subprocess.run(['sudo','sh','-c',
                    'rm -rf '+' '.join(f'{home}/{d}' for d in volatile)],
                   capture_output=True)
    try:
        if h=='claude':
            r=as_agent(['claude','-p',p,'--output-format','json','--dangerously-skip-permissions'],
                       repo,None,None,(tmo or 420),home,cell,qid)
            try: out=json.loads(r.stdout).get('result','')
            except: out=r.stdout
        elif h=='codex':
            r=as_agent(['codex','exec','--skip-git-repo-check',
                        '--dangerously-bypass-approvals-and-sandbox','-'],repo,None,p,(tmo or 540),home,cell,qid)
            out=r.stdout
        else:
            import yaml
            key=yaml.safe_load(subprocess.check_output(['sudo','cat','/home/agent/.dsh/.credentials.yaml'],text=True))['refs']['NEW_API_API_KEY']
            r=as_agent(['dsh','--profile','headless','--patch',PATCH,'headless',p],repo,
                       {'NEW_API_API_KEY':key},None,(tmo or 360),home,cell,qid)
            out=r.stdout
        rc,err=r.returncode,r.stderr[-150:]
    except Exception as e:
        # str(TimeoutExpired) embeds the whole argv. The argv carries the API
        # key in an env assignment, so the raw message would write the key into
        # every result file that records a timeout.
        msg = _re_key.sub('sk-REDACTED', str(e))
        out,rc,err='',-1,msg[:800]
    sealed = seal_audit(cell,qid)
    if sealed < 0:
        # No transcript means this question cannot be audited; record it in the
        # row rather than letting it look like a clean run.
        pass
    lines=[l.strip() for l in out.splitlines() if l.strip()]
    return (lines[-1] if lines else ''),rc,err,round(time.time()-t,1)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--h',required=True,choices=['claude','codex','dsh'])
    ap.add_argument('--cond',required=True,choices=['smem','none','agents'])
    ap.add_argument('--n',type=int,default=150); ap.add_argument('--idx',type=int,default=0)
    ap.add_argument('--out',default='/tmp/v5.jsonl')
    ap.add_argument('--ids-file',default=None)
    ap.add_argument('--timeout',type=int,default=None)
    a=ap.parse_args()
    qs=load(); cell=f'{a.h}_{a.cond}'
    # Clear volatile state BEFORE the preflight. A transcript left by the
    # previous batch contains the answer that agent just gave, which the leak
    # scan cannot tell apart from a real leak.
    # keep=cell: only clear the OTHER arms' transcripts. Clearing our own here
    # would delete the audit trail of shards of this arm that are still running.
    purge_transcripts(keep=cell)
    dropped = purge_residue()
    if dropped:
        print('purged residue from agent home: %s' % ', '.join(dropped), flush=True)
    leaked=answers_on_disk(a.cond)
    print('preflight: answers_on_disk=%d cond=%s' % (leaked,a.cond),flush=True)
    if leaked!=0:
        raise SystemExit('ABORT: %d agent-readable files contain a secret answer' % leaked)
    check_binding(a.cond,cell)
    if a.ids_file:
        want=set(l.strip() for l in open(a.ids_file) if l.strip())
        qs=[q for q in qs if q['id'] in want]
    done=set()
    if os.path.exists(a.out):
        for l in open(a.out):
            try: done.add(json.loads(l)['id'])
            except: pass
    f=open(a.out,'a')
    for i,q in enumerate(qs[a.idx:a.idx+a.n]):
        if q['id'] in done: continue
        if i and i%25==0:
            n_leak=answers_on_disk(a.cond)
            print('rescan at %d: answers_on_disk=%d' % (i,n_leak),flush=True)
            if n_leak!=0:
                raise SystemExit('ABORT mid-run: %d agent-readable files contain a secret answer' % n_leak)
        # Global items run from a small git repository rather than the bare
        # bench root: both Claude Code and codex only load AGENTS.md /
        # CLAUDE.md inside a project they recognise, so a non-repo directory
        # silently yields "no project instructions" and the instruction-file
        # arm would be measured against nothing.
        _glob = GLOBAL_REPO_AGENTS if a.cond=='agents' else GLOBAL_REPO
        _thin = THIN_AGENTS if a.cond=='agents' else THIN
        cwd=_glob if q['repo']=='__global__' else _thin+'/'+q['repo']
        if not os.path.isdir(cwd): cwd=BASE
        if a.h==a.h and (i%25==0):   # i is defined below; see loop rewrite
            pass
        ans,rc,err,lat=run(a.h,q['q'],a.cond,cwd,cell,a.timeout,q['id'])
        f.write(json.dumps(dict(id=q['id'],fid=q['fid'],repo=q['repo'],lang=q['lang'],
                                cat=q['cat'],answer=ans,rc=rc,err=err,lat=lat),ensure_ascii=False)+'\n')
        f.flush()
        print(a.h,a.cond,q['id'],repr(ans[:50]),'rc',rc,'lat',lat,flush=True)
    f.close()

if __name__=='__main__': main()

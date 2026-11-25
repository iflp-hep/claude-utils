#! /usr/bin/env python3
"""Show, filter and manage your grid tasks from bigpanda.

Needs panda-client for the OIDC token:  setupATLAS; lsetup panda
The first time it prints a CERN login URL; afterwards the token in ~/.pathena/.token
is refreshed automatically.
"""

import os
import sys
import json
import base64
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BIGPANDA = 'https://bigpanda.cern.ch'

USAGE = '''bigpanda.py
-----------

Download usage:

    bigpanda.py -d [-u USERNAME] [-o jobs.json] [-f "user.username.*"] [--days days]

Print/Filter/Sort usage:

    bigpanda.py [-o jobs.json] [-n|--taskname XXX] [-s|--status done] [--sort taskname]

Filter expressions (-n, -s): "a" contains a, "~a" does not contain a,
"a&&~b" all terms must hold, "a||b" any term must hold.

Failed jobs:

    bigpanda.py -s running --errors       # group failed jobs by error, per task
    bigpanda.py -n XXX --retry            # asks for confirmation (-y to skip)
'''

parser = argparse.ArgumentParser(description='Show jobs from bigpanda', usage=USAGE)

parser.add_argument('-o', dest='jobs_file', help='Jobs file (default: ~/.jobs.json)')

# Bigpanda download
parser.add_argument('-d', '--download', dest='download_jobs', action='store_true', help='Force download of jobs information from bigpanda')
parser.add_argument('-u', dest='username', help='Grid username (default: CERN username from the PanDA login token)')
parser.add_argument('-f', dest='download_filter', help='Download only tasks with name matching this (default: user.USERNAME.*)')
parser.add_argument('--days', dest='days_filter', default='15', help='Download tasks for the last X days (default: 15)')

# Filter
parser.add_argument('--db', dest='use_existing_db', action='store_true', help='Use existing db (no download)')
parser.add_argument('-i', '--taskid',   dest='taskid',   help='Filter by taskid')
parser.add_argument('-n', '--taskname', dest='taskname', help='Filter by taskname')
parser.add_argument('-s', '--status',   dest='status',   help='Filter by status')
parser.add_argument('--hide-broken', '--ib', dest='hide_broken', action='store_true', help='Don\'t show broken tasks')

# Sort
parser.add_argument('--sort', dest='sort', default='jeditaskid',  help='Sort by taskname/status (default: jeditaskid)')

# Other options
parser.add_argument('--all',   dest='show_all', action='store_true', help='Show the full task dict')
parser.add_argument('--stats', dest='show_full_stats', action='store_true', help='Show summary stats for matching tasks')
parser.add_argument('--errors', dest='show_errors', action='store_true', help='Group the failed jobs of matching tasks by error')
parser.add_argument('--max-jobs', dest='max_jobs', type=int, default=2000, help='Max failed jobs fetched per task for --errors (default: 2000)')

## panda actions
parser.add_argument('--retry', dest='retry', action='store_true', help='Retry selected tasks')
parser.add_argument('--kill',  dest='kill',  action='store_true', help='Kill selected tasks')
parser.add_argument('-y', '--yes', dest='yes', action='store_true', help='Don\'t ask for confirmation for --retry/--kill')

## for download
parser.add_argument('--dw', dest='download_list', action='store_true', help='Show taskname only')
parser.add_argument('--ext', dest='output_extension', help='Add extension to taskname (for download file)')
parser.add_argument('--list',  dest='show_list', action='store_true', help='Show id lists')

# Others
parser.add_argument('--links', dest='show_links', action='store_true', help='Show bigpanda links')
parser.add_argument('--mask',  dest='mask', action='store_true', help='Mask selected tasks to not show anymore (useful for broken tasks)')

args = parser.parse_args()


jobs_file        = os.path.expanduser('~/.jobs.json') if args.jobs_file is None else args.jobs_file
jobs_masked_file = os.path.expanduser('~/.jobs_masked.txt')

GREEN = '\033[0;32m%s\033[0m'
RED   = '\033[0;31m%s\033[0m'


# --- panda-client / bigpanda access -----------------------------------------------

_panda_client = None

def panda_client():
    """panda-client's Client module, configured for OIDC (same login as prun/pbook)."""
    global _panda_client
    if _panda_client is None:
        os.environ.setdefault('PANDA_AUTH', 'oidc')
        os.environ.setdefault('PANDA_AUTH_VO', 'atlas')
        os.environ.setdefault('PANDA_CONFIG_ROOT', os.path.expanduser('~/.pathena'))
        if 'PANDA_PYTHONPATH' in os.environ:
            sys.path.insert(0, os.environ['PANDA_PYTHONPATH'])
        try:
            from pandaclient import Client
        except ImportError:
            sys.exit('ERROR: panda-client not found. Run "setupATLAS; lsetup panda" first.')
        _panda_client = Client
    return _panda_client


_id_token = None

def id_token():
    """OIDC ID token, cached in ~/.pathena/.token and refreshed by panda-client.
    Prints a CERN login URL the first time, or once the refresh token has expired."""
    global _id_token
    if _id_token is None:
        client = panda_client()._HttpClient()
        client.get_id_token()
        _id_token = client.id_token
    return _id_token


def token_username():
    """CERN username (preferred_username) from the ID token, falling back to $USER."""
    try:
        payload = id_token().split('.')[1]
        payload += '=' * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload))['preferred_username']
    except Exception:
        return os.environ.get('USER')


def bigpanda_get(path, **params):
    """GET a bigpanda page as JSON (bigpanda needs a bearer token, SSO cookies no longer work)."""
    params['json'] = ''
    url = '%s/%s/?%s' % (BIGPANDA, path, urlencode(params))
    req = Request(url, headers={
        'Authorization': 'Bearer ' + id_token(),
        'Origin': 'atlas',
        'Accept': 'application/json',
        'Content-Type': 'application/json',
    })
    try:
        return urlopen(req, timeout=300).read().decode('utf-8')
    except HTTPError as e:
        sys.exit('ERROR: bigpanda returned HTTP %s for %s: %s' % (e.code, url, e.read().decode('utf-8', 'replace')[:500]))


# --- download ---------------------------------------------------------------------

if args.download_jobs or not os.path.isfile(jobs_file):
    need_download = True
elif args.use_existing_db:
    need_download = False
else:
    jobs_file_age = (datetime.now() - datetime.fromtimestamp(os.path.getmtime(jobs_file))).total_seconds()
    need_download = jobs_file_age > 900

if need_download:
    if args.download_filter is not None:
        filter_str = args.download_filter
    else:
        filter_str = 'user.%s*' % (args.username or token_username())
    output = bigpanda_get('tasks', taskname=filter_str, days=args.days_filter)

    if not isinstance(json.loads(output), list):
        sys.exit('ERROR: unexpected answer from bigpanda: %s' % output[:500])

    with open(jobs_file, 'w') as f:
        f.write(output)


# --- filtering --------------------------------------------------------------------

def match_term(term, value):
    """'abc' -> value contains abc, '~abc' -> value does not contain abc."""
    term = term.strip()
    if term.startswith('~'):
        return term[1:].strip() not in value
    return term in value


def filter_jobs(jobs, key, exp):
    if '&&' in exp:
        terms = exp.split('&&')
        return [j for j in jobs if all(match_term(t, j[key]) for t in terms)]
    if '||' in exp:
        terms = exp.split('||')
        return [j for j in jobs if any(match_term(t, j[key]) for t in terms)]
    return [j for j in jobs if match_term(exp, j[key])]


# --- printing ---------------------------------------------------------------------

def file_counts(j):
    dsinfo = j['dsinfo']
    return int(dsinfo['nfiles']), int(dsinfo['nfilesfinished']), int(dsinfo['nfilesfailed'])


def print_job(j, show_link=False):
    nfiles, nfiles_finished, nfiles_failed = file_counts(j)
    pct = 100. * nfiles_finished / nfiles if nfiles else 0.

    taskid = '%s/task/%s' % (BIGPANDA, j['jeditaskid']) if show_link else str(j['jeditaskid'])
    job_text = '{0: <10} {1: <110} {2: <12} {3: >5}/{4: >5} {5: >6.1f}%'.format(
        taskid, j['taskname'], j['status'], nfiles_finished, nfiles, pct)

    if nfiles_failed > 0:
        job_text += ' (failed: {0: >5})'.format(nfiles_failed)

    if j['status'] == 'done':
        print(GREEN % job_text)
    elif nfiles_failed > 0:
        print(RED % job_text)
    else:
        print(job_text)


def print_full_stats(jobs):
    if not jobs:
        return

    status_counts = Counter(j['status'] for j in jobs)
    total_nfiles = total_finished = total_failed = 0
    for j in jobs:
        nfiles, nfiles_finished, nfiles_failed = file_counts(j)
        total_nfiles += nfiles
        total_finished += nfiles_finished
        total_failed += nfiles_failed

    print('-' * 170)
    print('Tasks: %i  |  %s' % (len(jobs), '  '.join('%s: %i' % (s, n) for s, n in status_counts.most_common())))

    if total_nfiles == 0:
        return

    text = 'Files: {0}/{1} finished ({2:.2f}%), {3} failed ({4:.2f}%)'.format(
        total_finished, total_nfiles, 100. * total_finished / total_nfiles,
        total_failed, 100. * total_failed / total_nfiles)
    if total_nfiles == total_finished and total_failed == 0:
        print(GREEN % text)
    elif total_failed > 0:
        print(RED % text)
    else:
        print(text)


ERROR_COMPONENTS = ['pilot', 'exe', 'sup', 'ddm', 'brokerage', 'jobdispatcher', 'taskbuffer']

def job_errors(job):
    """List of (component, code, diag) for the non-zero error codes of a failed job."""
    errors = []
    for comp in ERROR_COMPONENTS:
        code = job.get(comp + 'errorcode') or 0
        if str(code) not in ('0', ''):
            diag = (job.get(comp + 'errordiag') or '').strip()
            errors.append((comp, str(code), diag[:150]))
    if not errors and str(job.get('transexitcode') or '0') not in ('0', ''):
        errors.append(('trans', str(job['transexitcode']), ''))
    return errors or [('unknown', '-', '')]


def print_errors(jobs):
    """Fetch failed jobs of each task with failures and group them by error."""
    tasks = [j for j in jobs if file_counts(j)[2] > 0 or j['status'] in ('failed', 'broken')]
    if not tasks:
        print('No failed files in the selected tasks.')
        return

    for t in tasks:
        data = json.loads(bigpanda_get('jobs', jeditaskid=t['jeditaskid'], jobstatus='failed', limit=args.max_jobs))
        failed = data.get('jobs', []) if isinstance(data, dict) else data

        print()
        print(RED % ('%s  %s  [%s]  %i failed jobs' % (t['jeditaskid'], t['taskname'], t['status'], len(failed))))
        if t.get('errordialog'):
            print('    task: %s' % t['errordialog'][:300])

        groups = Counter()
        sites = defaultdict(Counter)
        for job in failed:
            for err in job_errors(job):
                groups[err] += 1
                sites[err][job.get('computingsite', '?')] += 1

        for (comp, code, diag), n in groups.most_common():
            top_sites = ', '.join('%s(%i)' % s for s in sites[(comp, code, diag)].most_common(3))
            print('    {0: >5}x  {1}:{2}  {3}'.format(n, comp, code, diag))
            print('           sites: %s' % top_sites)
        print('    %s/task/%s/  (failed jobs: %s/jobs/?jeditaskid=%s&jobstatus=failed)' % (
            BIGPANDA, t['jeditaskid'], BIGPANDA, t['jeditaskid']))


def panda_action(jobs, action):
    """Retry or kill the selected tasks with panda-client (asks for confirmation unless -y)."""
    if not jobs:
        print('No tasks selected.')
        return

    print('Tasks to %s:' % action)
    for j in jobs:
        print('    %s  %s  [%s]' % (j['jeditaskid'], j['taskname'], j['status']))

    if not args.yes:
        answer = input('%s these %i tasks? [y/N] ' % (action.capitalize(), len(jobs))).strip().lower()
        if answer not in ('y', 'yes'):
            print('Nothing done.')
            return

    client = panda_client()
    func = client.retryTask if action == 'retry' else client.killTask
    for j in jobs:
        status, out = func(j['jeditaskid'])
        if status != 0:
            print(RED % ('%s: communication with panda failed (%s)' % (j['jeditaskid'], out)))
        else:
            print('%s: %s' % (j['jeditaskid'], out))


# --- main -------------------------------------------------------------------------

masked_jobs = []
if os.path.isfile(jobs_masked_file):
    with open(jobs_masked_file) as f:
        masked_jobs = [int(line) for line in f.read().split('\n') if line.strip()]


with open(jobs_file) as f:
    jobs = json.load(f)

jobs = [j for j in jobs if j['jeditaskid'] not in masked_jobs]

if args.hide_broken:
    jobs = [j for j in jobs if j['status'] != 'broken']

if args.taskname is not None:
    jobs = filter_jobs(jobs, 'taskname', args.taskname)

if args.status is not None:
    jobs = filter_jobs(jobs, 'status', args.status)

if args.taskid is not None:
    jobs = [j for j in jobs if args.taskid == str(j['jeditaskid'])]

jobs = sorted(jobs, key=lambda t: t[args.sort])

if args.mask and jobs:
    print('Masking the following tasks:')
    with open(jobs_masked_file, 'a+') as f:
        for j in jobs:
            f.write('%i\n' % j['jeditaskid'])

if args.show_list:
    print('[%s]' % ', '.join(str(j['jeditaskid']) for j in jobs))
else:
    for j in jobs:
        if args.show_all:
            print(j)
        elif args.download_list:
            task_name = j['taskname']
            if args.output_extension:
                task_name = task_name.rstrip('/') + args.output_extension
            if j['status'] == 'done':
                print(task_name)
            else:
                print('# (%s) %s' % (j['status'], task_name))
        else:
            print_job(j, args.show_links)

    if args.show_full_stats:
        print_full_stats(jobs)

if args.show_errors:
    print_errors(jobs)

if args.retry:
    panda_action(jobs, 'retry')
elif args.kill:
    panda_action(jobs, 'kill')

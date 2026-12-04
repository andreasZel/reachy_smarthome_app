#!/usr/bin/env node
// GitHub issues and pull requests via REST, token G_TOKEN from .env
import { readFileSync, existsSync } from 'node:fs';
import { execSync } from 'node:child_process';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');

const loadToken = () => {
    if (process.env.G_TOKEN) return process.env.G_TOKEN;
    const envPath = resolve(root, '.env');
    if (!existsSync(envPath)) return null;
    const line = readFileSync(envPath, 'utf8').split(/\r?\n/).find((l) => l.startsWith('G_TOKEN='));
    return line ? line.slice('G_TOKEN='.length).trim().replace(/^["']|["']$/g, '') : null;
};

const loadRepo = () => {
    const url = execSync('git remote get-url origin', { cwd: root }).toString().trim();
    const match = url.match(/github\.com[:/]([^/]+)\/(.+?)(\.git)?$/);
    if (!match) throw new Error(`Cannot parse origin url: ${url}`);
    return `${match[1]}/${match[2]}`;
};

const parseArgs = (argv) => {
    const flags = {};
    const positional = [];
    for (let i = 0; i < argv.length; i++) {
        if (argv[i].startsWith('--')) {
            flags[argv[i].slice(2)] = argv[i + 1];
            i++;
        } else positional.push(argv[i]);
    }
    return { flags, positional };
};

const token = loadToken();
if (!token) {
    console.error('G_TOKEN not found in environment or .env');
    process.exit(1);
}
const repo = loadRepo();

const api = async (method, path, body) => {
    const res = await fetch(`https://api.github.com/repos/${repo}${path}`, { method, headers: { Authorization: `Bearer ${token}`, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'repo-scripts' }, body: body ? JSON.stringify(body) : undefined });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(`${method} ${path} -> ${res.status}: ${data.message ?? ''}`);
    return data;
};

const readBody = (flags) => {
    if (flags['body-file']) return readFileSync(resolve(flags['body-file']), 'utf8');
    return flags.body ?? '';
};

const usage = `Usage:
  node scripts/github.mjs issue create --title <t> [--body <b> | --body-file <f>] [--labels a,b]
  node scripts/github.mjs issue list [--state open|closed|all]
  node scripts/github.mjs issue view <n>
  node scripts/github.mjs issue close <n>
  node scripts/github.mjs issue comment <n> (--body <b> | --body-file <f>)
  node scripts/github.mjs pr create --head <branch> [--base master] --title <t> [--body <b> | --body-file <f>]
  node scripts/github.mjs pr list [--state open|closed|all]
  node scripts/github.mjs pr view <n>`;

const [resource, action, ...rest] = process.argv.slice(2);
const { flags, positional } = parseArgs(rest);

const commands = {
    'issue create': async () => {
        const labels = flags.labels ? flags.labels.split(',') : undefined;
        const issue = await api('POST', '/issues', { title: flags.title, body: readBody(flags), labels });
        console.log(`#${issue.number} ${issue.html_url}`);
    },
    'issue list': async () => {
        const issues = await api('GET', `/issues?state=${flags.state ?? 'open'}&per_page=100`);
        issues.filter((i) => !i.pull_request).forEach((i) => console.log(`#${i.number}\t${i.state}\t${i.title}`));
    },
    'issue view': async () => {
        const issue = await api('GET', `/issues/${positional[0]}`);
        console.log(`#${issue.number} [${issue.state}] ${issue.title}\n${issue.html_url}\n\n${issue.body ?? ''}`);
    },
    'issue close': async () => {
        const issue = await api('PATCH', `/issues/${positional[0]}`, { state: 'closed' });
        console.log(`#${issue.number} closed`);
    },
    'issue comment': async () => {
        const comment = await api('POST', `/issues/${positional[0]}/comments`, { body: readBody(flags) });
        console.log(comment.html_url);
    },
    'pr create': async () => {
        const pr = await api('POST', '/pulls', { head: flags.head, base: flags.base ?? 'master', title: flags.title, body: readBody(flags) });
        console.log(`#${pr.number} ${pr.html_url}`);
    },
    'pr list': async () => {
        const prs = await api('GET', `/pulls?state=${flags.state ?? 'open'}&per_page=100`);
        prs.forEach((p) => console.log(`#${p.number}\t${p.state}\t${p.head.ref} -> ${p.base.ref}\t${p.title}`));
    },
    'pr view': async () => {
        const pr = await api('GET', `/pulls/${positional[0]}`);
        console.log(`#${pr.number} [${pr.state}${pr.merged ? ', merged' : ''}] ${pr.title}\n${pr.head.ref} -> ${pr.base.ref}\n${pr.html_url}\n\n${pr.body ?? ''}`);
    }
};

const command = commands[`${resource} ${action}`];
if (!command) {
    console.log(usage);
    process.exit(resource ? 1 : 0);
}
command().catch((err) => {
    console.error(err.message);
    process.exit(1);
});

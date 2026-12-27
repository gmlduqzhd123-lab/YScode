// 모음집 앱들의 마지막 수정 시각을 모아 updates.js 로 저장한다. (.github/workflows/updates.yml 이 2시간마다 실행)
// - index.html 의 앱 목록(id, url)을 읽어 저장소를 찾는다. 새 github.io 앱은 카드만 넣으면 자동으로 포함된다.
// - 자료 자동 수집처럼 로봇([bot])이 올린 커밋은 '업데이트'로 세지 않는다.
// - 읽지 못한 저장소(비공개 등)는 지난번 값을 그대로 둔다.
// 사용: GH_TOKEN=... node scripts/collect-updates.mjs
import { readFileSync, writeFileSync, existsSync } from 'node:fs';

const OWNER = 'gmlduqzhd123-lab';
// 주소만으로 저장소를 알 수 없는 앱 (Vercel)
const REPOS = {
    'physical': 'gmlduqzhd-eng/physical', 'ys-reading': `${OWNER}/Ys-Reading-`, 'writing-contest': `${OWNER}/Writing-Contest`,
    'hallyoswim': `${OWNER}/hallyo`, 'class-acave': `${OWNER}/Class-Acave`, 'ysschool': `${OWNER}/ysschool`,
};
const HEAD = '// 앱별 마지막 수정 시각. 자동으로 만드는 파일이라 직접 고치지 않는다. (scripts/collect-updates.mjs)\nwindow.YS_UPDATES = ';

const html = readFileSync('index.html', 'utf8');
const apps = [...html.matchAll(/^ {16}id: '([^']+)',[\s\S]*?^ {16}url: '([^']+)'/gm)].map(m => ({ id: m[1], url: m[2] }));
if (apps.length < 50) throw new Error(`앱 목록을 읽지 못했어요 (${apps.length}개)`);
const old = existsSync('updates.js') ? JSON.parse(readFileSync('updates.js', 'utf8').slice(HEAD.length).replace(/;\s*$/, '')) : {};

async function lastUpdate(repo) {
    for (let page = 1; page <= 3; page++) {
        const res = await fetch(`https://api.github.com/repos/${repo}/commits?per_page=100&page=${page}`, {
            headers: { Accept: 'application/vnd.github+json', ...(process.env.GH_TOKEN && { Authorization: `Bearer ${process.env.GH_TOKEN}` }) },
        });
        if (!res.ok) return null;
        const commits = await res.json();
        const human = commits.find(c => !/\[bot\]$/.test(c.author?.login ?? '') && !/\[bot\]$/.test(c.commit.author?.name ?? ''));
        if (human) return human.commit.committer.date;
        if (commits.length < 100) return null;
    }
    return null;
}

const dates = {};
for (const { id, url } of apps) {
    const own = url.match(new RegExp(`^https://${OWNER}\\.github\\.io/([^/]+)/`));
    const repo = REPOS[id] ?? (own && `${OWNER}/${own[1]}`);
    const date = (repo && await lastUpdate(repo).catch(() => null)) || old[id];
    if (date) dates[id] = date;
    else console.log(`수정일 없음: ${id}`);
}
writeFileSync('updates.js', HEAD + JSON.stringify(dates, null, 1) + ';\n');
console.log(`${Object.keys(dates).length}/${apps.length}개 저장`);

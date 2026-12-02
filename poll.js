// The vote for the next device: rebuilds the list in #poll from the open issues labelled next-device, with their
// 👍 counts, most votes first. Without an answer from the GitHub API (offline, its limit of 60 requests an hour) the
// list in the HTML stays as it is.
const POLL_API = 'https://api.github.com/repos/openware-project/openware-project.github.io/issues'
    + '?labels=next-device&state=open&per_page=100';

async function showPoll() {
    const list = document.getElementById('poll');
    const response = await fetch(POLL_API);
    if (!response.ok) return;
    const issues = await response.json();
    // GitHub's issue list lags behind new issues for a while: an empty answer keeps the list in the HTML.
    if (issues.length === 0) return;
    issues.sort((a, b) => b.reactions['+1'] - a.reactions['+1'] || a.number - b.number);
    list.replaceChildren(...issues.map((issue) => {
        // Titles read "<device> — <what it is>".
        const [name, what = ''] = issue.title.split(' — ');
        const item = document.createElement('li');
        const link = document.createElement('a');
        link.href = issue.html_url;
        link.textContent = name;
        const note = document.createElement('span');
        note.className = 'what';
        note.textContent = what;
        const votes = document.createElement('span');
        votes.className = 'votes';
        votes.textContent = `👍 ${issue.reactions['+1']}`;
        item.append(link, ' ', note, votes);
        return item;
    }));
}

showPoll().catch(() => {});

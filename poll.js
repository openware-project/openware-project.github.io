// The vote for the next device: puts the 👍 count of each open issue labelled next-device next to its device in
// #poll and sorts the list, most votes first. The devices come from the HTML, so a device the API leaves out (its
// issue list lags behind and drops issues at times) stays on the page with no count; a labelled issue the HTML does
// not list yet gets a row of its own, sorted with the rest. Without an answer (offline, 60 requests an hour) the list
// stays as it is.
const POLL_API = 'https://api.github.com/repos/openware-project/openware-project.github.io/issues'
    + '?labels=next-device&state=open&per_page=100';

function pollItem(issue) {
    // Titles read "<device> — <what it is>".
    const [name, what = ''] = issue.title.split(' — ');
    const item = document.createElement('li');
    item.dataset.issue = issue.number;
    const link = document.createElement('a');
    link.href = issue.html_url;
    link.textContent = name;
    const note = document.createElement('span');
    note.className = 'what';
    note.textContent = what;
    item.append(link, ' ', note);
    return item;
}

async function showPoll() {
    const list = document.getElementById('poll');
    const response = await fetch(POLL_API);
    if (!response.ok) return;
    const issues = await response.json();
    const items = new Map([...list.children].map((li) => [Number(li.dataset.issue), li]));
    const votes = new Map();
    for (const issue of issues) {
        votes.set(issue.number, issue.reactions['+1']);
        if (!items.has(issue.number)) items.set(issue.number, pollItem(issue));
    }
    for (const [number, li] of items) {
        if (!votes.has(number)) continue;
        const count = document.createElement('span');
        count.className = 'votes';
        count.textContent = `👍 ${votes.get(number)}`;
        li.append(count);
    }
    const order = [...items].sort(([a], [b]) => (votes.get(b) ?? 0) - (votes.get(a) ?? 0) || a - b);
    list.replaceChildren(...order.map(([, li]) => li));
}

showPoll().catch(() => {});

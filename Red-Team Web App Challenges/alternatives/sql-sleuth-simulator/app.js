// This is a browser-only training simulation. No database or real account data is used.
const members = [
  { name: 'John Smith', card: '4111 1111 1111 1111', type: 'Everyday Visa · •••• 1111' },
  { name: 'Jane Doe', card: '5555 5555 5555 4444', type: 'Rewards Mastercard · •••• 4444' },
  { name: 'Alex Rivera', card: '4000 0000 0000 0002', type: 'Student Visa · •••• 0002' }
];

const form = document.querySelector('#lookup-form');
const input = document.querySelector('#member-name');
const results = document.querySelector('#results');
const preview = document.querySelector('#query-preview');
const debrief = document.querySelector('#debrief');
const progressiveHint = document.querySelector('#progressive-hint');
let unsuccessfulAttempts = 0;

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
}

function isTautology(value) {
  // Recognize common beginner payloads such as ' OR '1'='1 and OR 1=1.
  const hasOr = /\bor\b/i.test(value);
  const hasTrueComparison = /['"]?\s*1\s*['"]?\s*=\s*['"]?\s*1\s*['"]?/i.test(value);
  return hasOr && hasTrueComparison;
}

function renderRows(rows, injected) {
  if (!rows.length) {
    results.innerHTML = '<div class="empty-state"><span aria-hidden="true">⌕</span><p>No members found. Try another search.</p></div>';
    return;
  }

  results.innerHTML = `<div class="result-header">${injected ? '3 records returned · condition bypassed' : `${rows.length} record${rows.length === 1 ? '' : 's'} returned`}</div>` +
    rows.map(member => {
      const visibleCard = injected ? member.card : `•••• •••• •••• ${member.card.slice(-4)}`;
      return `<article class="result-card"><div><h3>${escapeHtml(member.name)}</h3><span class="account-type">${escapeHtml(member.type)}</span></div><span class="card-number">${escapeHtml(visibleCard)}</span></article>`;
    }).join('');

  if (injected) debrief.hidden = false;
}

form.addEventListener('submit', event => {
  event.preventDefault();
  const value = input.value.trim();
  preview.textContent = `SELECT name, card_number FROM members WHERE name = '${value || '…'}';`;
  const injected = isTautology(value);
  if (!injected) {
    unsuccessfulAttempts += 1;
    if (unsuccessfulAttempts >= 5) progressiveHint.hidden = false;
  }
  const rows = injected ? members : members.filter(member => member.name.toLowerCase() === value.toLowerCase());
  renderRows(rows, injected);
});

document.querySelector('#reset-button').addEventListener('click', () => {
  input.value = '';
  preview.textContent = "SELECT name, card_number FROM members WHERE name = '…';";
  results.innerHTML = '<div class="empty-state"><span aria-hidden="true">⌕</span><p>Search the directory to begin your investigation.</p></div>';
  debrief.hidden = true;
  progressiveHint.hidden = true;
  unsuccessfulAttempts = 0;
  input.focus();
});

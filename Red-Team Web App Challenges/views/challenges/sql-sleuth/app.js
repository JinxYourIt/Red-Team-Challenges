const form = document.querySelector('#lookup-form');
const input = document.querySelector('#member-name');
const results = document.querySelector('#results');
const preview = document.querySelector('#query-preview');
const debrief = document.querySelector('#debrief');
const progressiveHint = document.querySelector('#progressive-hint');
let unsuccessfulAttempts = 0;

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
}

function renderRows(rows, injected) {
  if (!rows.length) {
    results.innerHTML = '<div class="empty-state"><span aria-hidden="true">⌕</span><p>No members found. Try another search.</p></div>';
    return;
  }

  results.innerHTML = `<div class="result-header">${rows.length} record${rows.length === 1 ? '' : 's'} returned${injected ? ' · condition bypassed' : ''}</div>` +
    rows.map(member => {
      const card = injected ? member.card_number : `•••• •••• •••• ${member.card_number.slice(-4)}`;
      return `<article class="result-card"><div><h3>${escapeHtml(member.name)}</h3><span class="account-type">${escapeHtml(member.account_type)}</span></div><span class="card-number">${escapeHtml(card)}</span></article>`;
    }).join('');

  if (injected) debrief.hidden = false;
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const value = input.value.trim();
  preview.textContent = `SELECT name, card_number, account_type FROM members WHERE name = '${value || '…'}'`;
  results.innerHTML = '<div class="empty-state"><p>Searching the member directory…</p></div>';

  try {
    const response = await fetch(`/api/sql/search?name=${encodeURIComponent(value)}`, {
      cache: 'no-store',
      headers: { 'X-Participant-Name': sessionStorage.getItem('participantName') || '' }
    });
    const payload = await response.json();
    if (!response.ok) {
      results.innerHTML = `<div class="empty-state"><p>${escapeHtml(payload.error || 'The database rejected that query.')}</p></div>`;
      unsuccessfulAttempts += 1;
      if (unsuccessfulAttempts >= 5) progressiveHint.hidden = false;
      return;
    }

    const injected = payload.solved;
    if (!injected) {
      unsuccessfulAttempts += 1;
      if (unsuccessfulAttempts >= 5) progressiveHint.hidden = false;
    }
    renderRows(payload.rows, injected);
  } catch (error) {
    results.innerHTML = '<div class="empty-state"><p>Could not reach the challenge hub. Start the server and reload this page.</p></div>';
  }
});

document.querySelector('#reset-button').addEventListener('click', () => {
  input.value = '';
  preview.textContent = "SELECT name, card_number, account_type FROM members WHERE name = '…'";
  results.innerHTML = '<div class="empty-state"><span aria-hidden="true">⌕</span><p>Search the directory to begin your investigation.</p></div>';
  debrief.hidden = true;
  progressiveHint.hidden = true;
  unsuccessfulAttempts = 0;
  input.focus();
});

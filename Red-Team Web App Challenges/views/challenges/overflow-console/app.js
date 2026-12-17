const form = document.querySelector('#overflow-form');
const input = document.querySelector('#input-data');
const consoleOutput = document.querySelector('#console-output');
const result = document.querySelector('#result');
const debrief = document.querySelector('#debrief');
const hint = document.querySelector('#progressive-hint');
const bufferFlag = document.querySelector('#buffer-flag');
const jokeAnswer = document.querySelector('#joke-answer');

form.addEventListener('submit', async event => {
  event.preventDefault();
  result.className = 'result';
  result.lastElementChild.textContent = 'Checking access code…';

  try {
    const response = await fetch('/api/overflow/try', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ input: input.value })
    });
    const data = await response.json();
    if (!response.ok) {
      result.className = 'result warning';
      result.lastElementChild.textContent = data.error || 'The request was rejected.';
      return;
    }

    consoleOutput.textContent = data.message;
    if (data.unlocked) {
      result.className = 'result success';
      result.lastElementChild.textContent = 'Access granted. The flag and answer are shown below.';
      bufferFlag.textContent = data.flag;
      jokeAnswer.textContent = data.joke_answer;
      debrief.hidden = false;
    } else {
      result.className = data.message.startsWith('The panel glitches') ? 'result warning' : 'result';
      result.lastElementChild.textContent = 'Console locked.';
    }
  } catch (error) {
    result.className = 'result warning';
    result.lastElementChild.textContent = 'Could not reach the challenge hub. Start the server and reload this page.';
  }
});

document.querySelector('#reset-button').addEventListener('click', () => {
  input.value = '';
  consoleOutput.textContent = 'Maintenance panel ready. Awaiting access code.';
  result.className = 'result';
  result.lastElementChild.textContent = 'Console locked.';
  debrief.hidden = true;
  hint.hidden = true;
  input.focus();
});

document.querySelector('#show-hint').addEventListener('click', event => {
  hint.hidden = !hint.hidden;
  event.currentTarget.textContent = hint.hidden ? 'Show hint' : 'Hide hint';
});

const button = document.querySelector('#staff-menu-button');
const response = document.querySelector('#response');
const hint = document.querySelector('#progressive-hint');
const debrief = document.querySelector('#debrief');
const specialMessage = document.querySelector('#special-message');
let unsuccessfulAttempts = 0;

button.addEventListener('click', async () => {
  button.disabled = true;
  response.className = 'response';
  response.lastElementChild.textContent = 'Checking your access…';

  try {
    const result = await fetch('/api/cookie/staff-menu', {
      cache: 'no-store',
      headers: { 'X-Participant-Name': sessionStorage.getItem('participantName') || '' }
    });
    const data = await result.json();
    if (result.status === 400 || result.status === 500) {
      response.className = 'response warning';
      response.lastElementChild.textContent = data.error || data.message;
      return;
    }
    if (data.allowed) {
      response.className = 'response success';
      response.lastElementChild.textContent = data.message;
      specialMessage.textContent = `${data.message} Your promo code is ${data.special}. The server accepted the access value sent by your browser.`;
      debrief.hidden = false;
    } else {
      unsuccessfulAttempts += 1;
      response.className = 'response';
      response.lastElementChild.textContent = data.message;
      if (unsuccessfulAttempts >= 5) hint.hidden = false;
    }
  } catch (error) {
    response.className = 'response warning';
    response.lastElementChild.textContent = 'Could not reach the challenge hub. Start the server and reload this page.';
  } finally {
    button.disabled = false;
  }
});

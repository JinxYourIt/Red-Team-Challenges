const button = document.querySelector('#staff-menu-button');
const response = document.querySelector('#response');
const hint = document.querySelector('#progressive-hint');
const debrief = document.querySelector('#debrief');
const specialMessage = document.querySelector('#special-message');
const discountMessage = document.querySelector('#discount-message');

button.addEventListener('click', async () => {
  button.disabled = true;
  response.className = 'response';
  response.lastElementChild.textContent = 'Checking your access…';

  try {
    const result = await fetch('/api/cookie/staff-menu', {
      cache: 'no-store'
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
      discountMessage.textContent = `Available discount: ${data.available_discount}`;
      discountMessage.hidden = false;
      debrief.hidden = false;
    } else {
      response.className = 'response';
      response.lastElementChild.textContent = data.message;
    }
  } catch (error) {
    response.className = 'response warning';
    response.lastElementChild.textContent = 'Could not reach the challenge hub. Start the server and reload this page.';
  } finally {
    button.disabled = false;
  }
});

document.querySelector('#show-hint').addEventListener('click', event => {
  hint.hidden = !hint.hidden;
  event.currentTarget.textContent = hint.hidden ? 'Show hint' : 'Hide hint';
});

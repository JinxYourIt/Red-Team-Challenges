const form = document.querySelector('#participant-form');
const input = document.querySelector('#participant-name');
const status = document.querySelector('#participant-status');
const challengeLinks = document.querySelectorAll('.mission-card.requires-code');
const participantNamePattern = /^[^\u0000-\u001F\u007F]{1,64}$/;

function setParticipantName(name) {
  const validName = participantNamePattern.test(name);
  challengeLinks.forEach(link => link.setAttribute('aria-disabled', String(!validName)));
  if (validName) {
    sessionStorage.setItem('participantName', name);
    input.value = name;
    status.textContent = `Results will be recorded under ${name}.`;
  } else {
    sessionStorage.removeItem('participantName');
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  const name = input.value.trim();
  if (!participantNamePattern.test(name)) {
    status.textContent = 'Enter a name of up to 64 characters.';
    return;
  }
  setParticipantName(name);
});

challengeLinks.forEach(link => link.addEventListener('click', event => {
  if (!sessionStorage.getItem('participantName')) {
    event.preventDefault();
    status.textContent = 'Enter your name before starting a challenge.';
    input.focus();
  }
}));

setParticipantName((sessionStorage.getItem('participantName') || '').trim());
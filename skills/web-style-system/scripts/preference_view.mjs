// No writes, navigation or authority. Revised choices require a fresh preview.
const message = document.querySelector('[role=status]')
const approve = document.querySelector('#approve')
const choices = [...document.querySelectorAll('[data-choice]')]
const requests = new Map()
for (const card of choices) {
  for (const button of card.querySelectorAll('button')) {
    button.addEventListener('click', () => {
      const action = button.dataset.action === 'change' ? 'Change' : 'Defer'
      requests.set(card.dataset.choice, action)
      card.querySelector('.controls strong').textContent = action + ' requested'
      if (approve) approve.disabled = true
      const kept = choices.length - requests.size
      document.querySelector('#count').textContent = kept + ' unchanged. A fresh review is required.'
      const summary = [...requests].map(([id, verb]) => verb + ' ' + id).join(', ')
      message.textContent = 'Ask your assistant for a revised proposal. ' + summary + '. No decision recorded.'
      message.focus()
    })
  }
}
approve?.addEventListener('click', () => {
  if (requests.size) return
  message.textContent = 'To confirm, send this reply to your assistant. ' + approve.textContent + ' for review ' + approve.dataset.review + '.'
  message.focus()
})

for (const button of document.querySelectorAll('[data-copy-prompt]')) {
  const panel = button.closest('.prompt-sheet')
  const prompt = panel.querySelector('[tabindex="-1"]')
  const feedback = panel.querySelector('[data-copy-status]')
  button.hidden = false
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(prompt.textContent.trim())
      feedback.textContent = feedback.dataset.copied
    } catch {
      prompt.focus({preventScroll: true})
      const range = document.createRange()
      range.selectNodeContents(prompt)
      const selection = window.getSelection()
      selection.removeAllRanges()
      selection.addRange(range)
      feedback.textContent = feedback.dataset.selected
    }
  })
}

// Campaign links may point directly at the offline troubleshooting prompt.
function openPrompt() {
  const target = document.getElementById(location.hash.slice(1))
  if (target?.matches('details.guide-fold')) target.open = true
}
openPrompt()
window.addEventListener('hashchange', openPrompt)

(() => {
  const root = document.querySelector("[data-score-example]")
  if (!root) return

  const output = root.querySelector("[data-score-output]")
  const status = root.querySelector("[data-score-status]")
  const name = root.querySelector("[data-score-name]")
  const title = root.querySelector("[data-score-title]")
  const source = root.querySelector("[data-score-source]")
  const key = "example.score-button.points"
  let persistent = true
  let points = 0

  try {
    const saved = Number(localStorage.getItem(key))
    points = Number.isFinite(saved) && saved >= 0 ? Math.floor(saved) : 0
    localStorage.setItem(key, String(points))
  } catch (_error) {
    persistent = false
  }

  const render = () => {
    output.textContent = String(points)
    status.textContent = persistent ? root.dataset.saved : root.dataset.memory
  }

  const save = () => {
    if (!persistent) return
    try {
      localStorage.setItem(key, String(points))
    } catch (_error) {
      persistent = false
    }
  }

  root.querySelector("[data-score-add]").addEventListener("click", () => {
    points += 1
    save()
    render()
  })
  root.querySelector("[data-score-reset]").addEventListener("click", () => {
    points = 0
    save()
    render()
  })
  name.addEventListener("input", () => {
    title.textContent = name.value.trim() || name.defaultValue
  })
  root.querySelector("[data-score-download]").addEventListener("click", () => {
    const toolName = name.value.trim() || name.defaultValue
    const generated = new DOMParser().parseFromString(source.content.textContent, "text/html")
    generated.title = toolName
    generated.querySelector("h1").textContent = toolName
    const html = "<!doctype html>\n" + generated.documentElement.outerHTML
    const blobUrl = URL.createObjectURL(new Blob([html], {type: "text/html;charset=utf-8"}))
    const download = document.createElement("a")
    const safeName = toolName.replace(/[\\/:*?"<>|\u0000-\u001f]/g, " ").trim().slice(0, 48)
    download.href = blobUrl
    download.download = (safeName || "score-button") + ".html"
    download.click()
    setTimeout(() => URL.revokeObjectURL(blobUrl), 0)
  })
  root.hidden = false
  render()
})()

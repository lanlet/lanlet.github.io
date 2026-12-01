# A score button you can keep on one phone / 手机上的计分按钮

Create an empty directory named `app`. Save the following two files inside it with UTF-8 encoding. The score remains in the current browser after a reload when storage is available. If storage is blocked, the button still works until the page closes and says that it could not save. Friends who receive the program file start with their own score. This example uses no external dependencies or Host APIs.

新建 `app` 目录，分别保存下面两个 UTF-8 文件。按按钮记一分；浏览器允许存储时，刷新后分数会保留。若存储被禁用，按钮在本页关闭前仍可使用，并会明确提示无法保存。把程序转交给朋友，各自的浏览器独立存分。这个示例只用标准 HTML 和 JavaScript。

## manifest.json

```json
{"id":"example.score-button","name":"Score button · 计分按钮","version":"1.0.0","entry":"index.html"}
```

## index.html

```html
<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>计分按钮 · Score button</title>
<style>
  body { max-width: 32rem; margin: 3rem auto; padding: 1rem; font: 1.25rem system-ui; }
  output { display: block; font-size: 4rem; margin-block: 1rem; }
  button { padding: .65rem 1.5rem; font: inherit; }
</style>
<main>
  <h1>计分按钮 · Score button</h1>
  <output id="score" aria-live="polite">0</output>
  <button type="button" id="point">加一分 · Add a point</button>
  <button type="button" id="reset">归零 · Reset</button>
  <p id="status" aria-live="polite"></p>
</main>
<script>
  const score = document.querySelector("#score")
  const status = document.querySelector("#status")
  let points = 0
  let canSave = true
  try {
    const saved = Number(localStorage.getItem("score"))
    points = Number.isFinite(saved) && saved >= 0 ? Math.floor(saved) : 0
  } catch (error) {
    canSave = false
  }
  const render = () => {
    score.textContent = points
    status.textContent = canSave
      ? "已保存在这台设备 · Saved on this device"
      : "无法保存；关闭前仍可计分 · Works until this page closes"
  }
  const save = () => {
    if (canSave) {
      try {
        localStorage.setItem("score", String(points))
      } catch (error) {
        canSave = false
      }
    }
  }
  document.querySelector("#point").addEventListener("click", () => {
    points += 1
    save()
    render()
  })
  document.querySelector("#reset").addEventListener("click", () => {
    points = 0
    save()
    render()
  })
  render()
</script>
</html>
```

Follow the [creation guide](start.md) to pack these files. Substitute `example.score-button` wherever the guide uses `friends.score`. 用[中文指南](start.zh.md)打包时，请将示例命令中的 ID 换成 `example.score-button`。给自己的新作品选一个新 ID。

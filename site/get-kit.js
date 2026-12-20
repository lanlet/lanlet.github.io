// Lanlet editable examples and delivery scripts · MIT (see LICENSE.txt below).
// With Node.js 20+, run "node get-kit.js" in a new workspace.
// Only writes source text into a new directory. No downloads or commands.
const files = __LANLET_SOURCE_FILES__

async function unpack() {
  const { mkdir, writeFile } = await import('node:fs/promises')
  const { dirname, join } = await import('node:path')
  const root = 'lanlet-kit'
  await mkdir(root)
  for (const [name, text] of Object.entries(files)) {
    if (!name.split('/').every(part => /^[a-zA-Z0-9][a-zA-Z0-9._-]*$/.test(part)))
      throw Error('Invalid source path: ' + name)
    const file = join(root, name)
    await mkdir(dirname(file), {recursive: true})
    await writeFile(file, text, {flag: 'wx'})
  }
  console.log('Created lanlet-kit/ · See SKILL.md and examples/')
}

unpack().catch(error => {
  console.error(error.code === 'EEXIST' ? 'Choose a new working directory.' : error.message)
  process.exitCode = 1
})

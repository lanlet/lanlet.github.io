// Keep the app's existing one-key storage format. One setItem commits a
// complete, validated revision. Storage failures leave the old value intact.
export function progressStore({ id, key, schema, validate, initial }) {
  function checked(data) {
    if (!validate(data)) throw new Error('进度内容无效')
    return data
  }

  function read() {
    const raw = localStorage.getItem(key)
    return checked(raw === null ? initial : JSON.parse(raw))
  }

  function write(data) {
    localStorage.setItem(key, JSON.stringify(checked(data)))
  }

  function backup() {
    return JSON.stringify({ id, schema, data: read() })
  }

  function preview(text) {
    const value = JSON.parse(text)
    if (value?.id !== id) throw new Error('这份备份属于另一个作品')
    if (value.schema !== schema) throw new Error('这份备份的数据版本不兼容')
    return checked(value.data)
  }

  return { read, write, backup, preview }
}

# 同一热点上的多人作品

老师在电脑打开行星课，同学用手机浏览器加入。每个人点一个答案，迟到的同学也能看到当前统计。老师离开前，同学可以保存软件，下次自己开课。答题与存档只用本机，一起答题需要能连到同一台 Host，全程可断开互联网。

## 先跑一次

用 [官网源码下载脚本](https://lanlet.org/kit/get-kit.js) 取回 `examples/astro/`。在新目录保存脚本，使用 Node.js 20+ 运行 `node get-kit.js`，再进入 `lanlet-kit/`。它是工作室行星小课堂的 MIT 参考工程，不需前端构建。下例在含有 `examples/` 的目录执行。将 `../lanlet` 换成实际的 CLI 路径（[下载与核验](delivery.md)）。选择自己有权共享作品的可信网络，访客可以下载完整软件。

```sh
../lanlet pack examples/astro demo.astro-1.1.0.lanlet
../lanlet check demo.astro-1.1.0.lanlet
../lanlet --data classroom-A install demo.astro-1.1.0.lanlet
../lanlet --data classroom-A serve --port 0 --share demo.astro
```

1. 老师打开输出的本机目录，进入「行星小课堂」，选水星。公开 CLI 0.4.7 使用终端 LAN 行的目录地址，另一端打开目录再点作品。该版本不支持课堂内查询地址。手机上的 `127.0.0.1` 只会指向手机自己。
2. 另一位同学打开同一课堂。应先看到一份提交，选金星后两边都显示「本轮提交 2 份 · 正确 1 份」。目录和作品用不同端口。如果只进得了目录，请检查热点设备隔离和网络访问策略。
3. 留着两个页面，按 Ctrl+C 停 Host，再运行同一条 `serve` 命令。只要作品地址没变，两边会自动补齐仍打开的页面所选答案。目录端口可变，旧目录链接需要更新。关闭任意一个页面后，另一端的在线页数和提交数各少一份。
4. 同学想带走课件时，在 0.4.7 回到 LAN 目录点「下载功能包」，或请老师用 export 导出。把收到的 ZIP 或 `.lanlet` 导入自己的 Lanlet。答题进度由各自的浏览器保管，需要迁移时单独使用「备份与恢复我的进度」。

先停 A，再在收件人的干净库和新浏览器配置中验证。以下假定下载文件叫 `demo.astro.zip`。另开终端执行最后两行，核对导出文件和原包的 SHA-256 相同。一次只启动一套同包 Host，避免争用同机的稳定端口。

```sh
../lanlet --data classroom-B install demo.astro.zip
../lanlet --data classroom-B serve --port 0 --share demo.astro
# 另一终端
../lanlet --data classroom-B export demo.astro for-friend.lanlet
../lanlet check for-friend.lanlet
```

## 给已有作品加上同步

复制 `examples/astro/assets/lanlet-room.js` 和许可文本。在包根的 HTML 中放入下面的代码。所有人进入同一 Host 的同一包、同一频道。用新的作品 ID 发行自己的应用，后续更新沿用自己的 ID。

```html
<button id="ready">我准备好了</button>
<button id="undo">撤回</button>
<output id="count" aria-live="polite"></output>
<script type="module">
  import { joinRoom } from './assets/lanlet-room.js'
  const room = joinRoom('lesson-ready-v1', {
    accept: value => value === true,
    render({ online, count, values }) {
      document.querySelector('#count').textContent = online
        ? values.length + ' / ' + count + ' 已准备'
        : '连接中，暂存本页的选择'
    }
  })
  document.querySelector('#ready').onclick = () => room.set(true)
  document.querySelector('#undo').onclick = () => room.set(null)
</script>
```

| 调用或事件 | 使用约定 |
| --- | --- |
| `joinRoom(channel, { accept, render })` | 频道名 1–64 个 ASCII 字母、数字、下划线或短横线。返回一个页面内的连接。频道名区分不同房间或消息版本，不能代替鉴权。 |
| `accept(value)` | 用无副作用的函数检查双方的数据，例如 `n => [0,1,2].includes(n)`。只传小型、可序列化的 JSON 值，提交后不再原地修改。 |
| `room.set(value)` | 新值替换本页的旧值，本地立即更新。传 `null` 撤回。无效的本机值抛出异常，收到不合规的数据会忽略。 |
| `render({ online, count, values })` | 初次调用在连接前。每次变化按完整快照重绘。`online` 表示收到 Host 的欢迎消息。`count` 含本页，`values` 只含已提交的值，顺序不代表身份。断开后只显示本页。 |
| `room.close()` | 页面内切换房间或组件卸载时调用，取消重试，结束连接。重新加入时新建连接。 |

`joinRoom` 使用[通用 WebSocket](host.md#3-通用-websocket)。Host 转发给其他连接，发送方自己更新界面。欢迎时广播本页已有的值，加入时老成员向新连接单播各自的值，离开时删除其记录。断开后按 0.5 到 10 秒的间隔逐步放慢重试。重连会产生新连接 ID，双方重新交换当前值。刷新页面会重新答题，本机累计次数仍沿用 `astro.hits`。

这适合课堂即时举手、准备状态和公开投票。每个标签页算一名参与者，消息会发给其他页面。请勿发送隐私、密码或需要保密的答案。若要独立裁决动作、保留席位或按玩家展示不同内容，需另外设计状态校验和访问控制，见 [Host 规范](host.md)。不要以临时连接 ID 作为永久玩家身份。

`assets/quiz.js` 演示怎样按需读取同源的 `/_lanlet/links`，展示可访问的地址，并把同源 `/_lanlet/package.zip` 留给需要带走软件的人。这些是较新 Host 的可选扩展。0.4.7 会返回 404，课件提示回到目录。自动交付脚本把 HTTP 错误判为失败，在 0.4.7 上请从目录单独验收下载。确认软件文件和访问地址两种路径都能找到，再让原设备离线。

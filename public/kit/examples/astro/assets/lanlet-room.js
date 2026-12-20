// One public value per open page. The Host relays messages but stores no history.
export function joinRoom(channel, { accept, render }) {
  if (!/^[a-zA-Z0-9_-]{1,64}$/.test(channel)) throw new TypeError('Invalid channel');
  const url = new URL('/_lanlet/ws', location.href);
  url.protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
  url.searchParams.set('channel', channel);

  const peers = new Map();
  let socket, retry, backoff = 500;
  let online = false, mine = null;

  function show() {
    const values = [mine, ...peers.values()].filter(value => value !== null);
    render({ online, count: peers.size + 1, values });
  }

  function send(to) {
    if (online && socket.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ type: 'send', to, data: mine }));
    }
  }

  function connect() {
    socket = new WebSocket(url);
    socket.onmessage = ({ data }) => {
      let event;
      try { event = JSON.parse(data); } catch { return; }
      switch (event?.type) {
        case 'welcome':
          online = true;
          backoff = 500;
          for (const id of event.peers) peers.set(id, null);
          if (mine !== null) send();
          break;
        case 'join':
          peers.set(event.id, null);
          if (mine !== null) send(event.id);
          break;
        case 'leave':
          peers.delete(event.id);
          break;
        case 'message':
          if (!peers.has(event.from)) return;
          if (event.data !== null && !accept(event.data)) return;
          peers.set(event.from, event.data);
          break;
        default:
          return;
      }
      show();
    };

    socket.onclose = () => {
      online = false;
      peers.clear(); // Only our own value survives. Reconnecting assigns new IDs.
      retry = setTimeout(connect, backoff);
      backoff = Math.min(10000, backoff * 2);
      show();
    };
  }

  show();
  connect();
  return {
    set(value) {
      if (value !== null && !accept(value)) throw new TypeError('Invalid value');
      mine = value;
      send();
      show();
    },
    close() {
      clearTimeout(retry);
      socket.onclose = socket.onmessage = null;
      socket.close();
      online = false;
      peers.clear();
    }
  };
}

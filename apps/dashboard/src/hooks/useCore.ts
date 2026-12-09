import { useEffect, useState } from 'react';
import { isSnapshot, type Snapshot } from '../contracts';

export function useCore() {
  const [state, setState] = useState<Snapshot | null>(null);
  const [online, setOnline] = useState(false);
  useEffect(() => {
    let stopped = false;
    let socket: WebSocket | undefined;
    let timer: number | undefined;
    const connect = () => {
      if (stopped) return;
      const scheme = location.protocol === 'https:' ? 'wss:' : 'ws:';
      socket = new WebSocket(`${scheme}//${location.host}/ws/state`);
      socket.onmessage = event => {
        if (stopped) return;
        try {
          const incoming: unknown = JSON.parse(event.data);
          if (!isSnapshot(incoming)) throw new Error('Invalid snapshot');
          setState(incoming);
          setOnline(true);
        } catch { setOnline(false); socket?.close(); }
      };
      socket.onclose = () => {
        if (stopped) return;
        setOnline(false);
        timer = window.setTimeout(connect, 1500);
      };
      socket.onerror = () => socket?.close();
    };
    connect();
    return () => {
      stopped = true;
      if (timer !== undefined) clearTimeout(timer);
      socket?.close();
    };
  }, []);
  return { state, online };
}

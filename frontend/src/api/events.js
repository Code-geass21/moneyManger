import { useEffect } from "react";

export function useLiveEvents(onEvent) {
  useEffect(() => {
    const source = new EventSource("/api/events");
    const handleConnected = (e) => onEvent?.("connected", JSON.parse(e.data));
    const handleHeartbeat = (e) => onEvent?.("heartbeat", JSON.parse(e.data));

    source.addEventListener("connected", handleConnected);
    source.addEventListener("heartbeat", handleHeartbeat);
    return () => {
      source.removeEventListener("connected", handleConnected);
      source.removeEventListener("heartbeat", handleHeartbeat);
      source.close();
    };
  }, [onEvent]);
}

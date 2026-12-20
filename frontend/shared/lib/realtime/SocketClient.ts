import { io, type Socket } from "socket.io-client";
import { logger } from "@/shared/lib/logger";
import { guidedTransport } from "@/shared/lib/guided-transport";
import { BaseSubscriberRealtime } from "./BaseSubscriberRealtime";

export class SocketClient<
  TEvents extends Record<string, unknown> = Record<string, unknown>,
> extends BaseSubscriberRealtime<TEvents> {
  private socket: Socket | null = null;

  connect(url?: string) {
    const baseUrl = url || (typeof window !== "undefined" ? window.location.origin : "http://localhost:5173");

    if (this.socket) return;

    this.socket = io(baseUrl, { autoConnect: true, path: "/socket.io", transports: ["websocket", "polling"] });

    this.socket.onAny((event: string, payload: unknown) => {
      logger.debug("[SocketClient] event", event, payload);
      // Na partida guiada só chegam às telas os avisos da sala e do lobby
      if (guidedTransport()?.acceptsRealtime(event) === false) return;
      this.notify(event, payload as TEvents[keyof TEvents]);
    });

    this.socket.on("connect", () => {
      logger.debug("[SocketClient] connected");
      this.setConnected(true);
    });

    this.socket.on("disconnect", () => {
      logger.debug("[SocketClient] disconnected");
      this.setConnected(false);
    });

    this.socket.on("subscribed", (payload) => {
      logger.debug("[SocketClient] subscription confirmed", payload);
    });
  }

  send(event: string, payload: unknown) {
    this.socket?.emit(event, payload);
  }

  protected async updateBackendSubscription(): Promise<void> {
    if (!this.socket) return;
    const events = Array.from(this.listeners.keys());
    this.socket.emit("subscribe", { events });
  }
}

import { createEventSource } from "../../../service/api";
import { INotificationStreamService, NotificationEvent } from "./INotificationStreamService";

export class ApiNotificationStreamService implements INotificationStreamService {
  subscribe(onMessage: (data: NotificationEvent) => void): () => void {
    const eventSource = createEventSource(`/events/stream`);

    eventSource.onmessage = (event) => {
      try {
        onMessage(JSON.parse(event.data) as NotificationEvent);
      } catch {
        // mensaje que no es JSON: se ignora
      }
    };

    return () => eventSource.close();
  }
}

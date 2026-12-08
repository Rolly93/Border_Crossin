import { createEventSource } from "../../../service/api";
import { INotificationStreamService, NotificationEvent } from "./INotificationStreamService";

export class ApiNotificationStreamService implements INotificationStreamService {
<<<<<<< HEAD
    subscribe(onMessage: (data: NotificationEvent) => void): () => void {
        try {
            const eventSource = createEventSource(`/events/stream`);

            eventSource.onmessage = (event) => {
                const data: NotificationEvent = JSON.parse(event.data);
                onMessage(data);
            }

            return () => eventSource.close();



        } catch (error: any) {
            console.log(error);
            throw error.message
        }
    }
}
=======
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
>>>>>>> feature/migrate-types-to-fastapi

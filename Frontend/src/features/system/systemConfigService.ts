import { createApiClient } from "@/service/api";
import { components } from "@/types/api";

type TScacRequest = components["schemas"]["ScacRequest"];

const api = createApiClient();

<<<<<<< HEAD
export const systemConfigService = {
  async getScac(): Promise<string | null> {
    try {
      const response = await api.get<{ scac: string | null }>("/system/config");
      return response.data.scac;


    } catch (error: any) {
      console.log(error);
      throw error.message
    }
  },

  async setScac(scac: string): Promise<string> {
    try {
      const body: TScacRequest = { scac };
      const response = await api.put<TScacRequest>("/system/config", body);
      return response.data.scac;



    } catch (error: any) {
      console.log(error);
      throw error.message
    }
=======
// Los errores se propagan completos: quien llama muestra el mensaje del servidor.
export const systemConfigService = {
  async getScac(): Promise<string | null> {
    const response = await api.get<{ scac: string | null }>("/system/config");
    return response.data.scac;
  },

  async setScac(scac: string): Promise<string> {
    const body: TScacRequest = { scac };
    const response = await api.put<TScacRequest>("/system/config", body);
    return response.data.scac;
>>>>>>> feature/migrate-types-to-fastapi
  },
};

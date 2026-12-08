/** @format */

import { useCallback, useEffect, useState } from "react";
import { clientService } from "../service/clientService";
import { usePaginatedList } from "@/components/hook/usePaginaterList";
<<<<<<< HEAD
=======
import { getErrorMessage } from "@/components/utils/errorMessage";
>>>>>>> feature/migrate-types-to-fastapi
import { components } from "@/types/api";

export type TClientOption = components["schemas"]["ClientOptionResponse"];
export type TClientResponse = components["schemas"]["ClientPaginateData"];
export type TClientRequest = components["schemas"]["ClientRequest"];
export type TClientReferenceRule = components["schemas"]["ReferenceRuleOut"];
export type TPaginatedClientResponse =
  components["schemas"]["PaginatedClientResponse"];

export type TClientMetricsResponse =
  components["schemas"]["MetricsClientResponse"];

export function useClients() {
  const fetchFn = useCallback(
    (page: number, size: number) => clientService.getPaginated(page, size),
    [],
  );

  const {
    data: clients,
    hasMore,
    loading,
    error,
    setError,
    fetchPage,
    fetchNextPage,
  } = usePaginatedList<TClientResponse>(fetchFn);

  const updateClient = async (
    id: number,
    updatedData: TClientResponse):
    Promise<TClientResponse> => {

    const updated = await clientService.update(id, updatedData);
    await fetchPage(1);

    await fetchClientsMetrics();
    return updated;
  };




  const [clientsName, setClientsName] = useState<TClientOption[]>([]);
  const [metrics, setMetrics] = useState<TClientMetricsResponse>({
    totalClients: 0,
    emailService: 0,
    sftpService: 0,
  });

  const getClientList = async (): Promise<TClientOption[] | null> => {
    const data = await clientService.getAll();

    const safeData = Array.isArray(data) ? data : (data as any)?.clients || [];
    const clienteName = safeData.map((c: any) => ({ name: c.name, id: c.id }));

    setClientsName(clienteName);

    return clienteName;
  };

  useEffect(() => {
    getClientList();
  }, []);

  const fetchClientsMetrics = useCallback(async () => {
    try {
      const data = await clientService.getMetrics();
      setMetrics(data);
<<<<<<< HEAD
    } catch (error: any) {
      setError(`Error al cargar datos ${error.message}`);
      throw error;
=======
    } catch (err) {
      // No se relanza: lo guardado ya se guardó, solo falló recargar.
      setError(getErrorMessage(err, "No se pudieron cargar las métricas"));
>>>>>>> feature/migrate-types-to-fastapi
    }
  }, [setError]);

  useEffect(() => {
    fetchClientsMetrics();
  }, [fetchClientsMetrics]);

  const addClient = async (
    newClientData: TClientRequest,
  ): Promise<TClientResponse> => {
<<<<<<< HEAD
    try {
      const createClient = await clientService.insert(newClientData);
      await fetchPage(1);
      await fetchClientsMetrics();
      return createClient;
    } catch (error: any) {
      setError(error.message);
      throw error;
    }
=======
    // El error sube al formulario; `error` es solo de la lista.
    const createClient = await clientService.insert(newClientData);
    await fetchPage(1);
    await fetchClientsMetrics();
    return createClient;
>>>>>>> feature/migrate-types-to-fastapi
  };






  const deleteCliente = async (id: number) => {
    try {
      const clientDelete = await clientService.delete(id);
      await fetchPage(1);
      await fetchClientsMetrics();
      return clientDelete;
<<<<<<< HEAD
    } catch (error: any) {
      setError(error.message);
      throw error;
=======
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo eliminar el cliente"));
>>>>>>> feature/migrate-types-to-fastapi
    }
  };

  const reActiveCliente = async (id: number) => {
    try {
      const clientDelete = await clientService.active(id);
      await fetchPage(1);
      await fetchClientsMetrics();
      return clientDelete;
<<<<<<< HEAD
    } catch (error: any) {
      setError(error.message);
      throw error;
=======
    } catch (err) {
      setError(getErrorMessage(err, "No se pudo reactivar el cliente"));
>>>>>>> feature/migrate-types-to-fastapi
    }
  };

  return {
    clients,
    loading,
    error,
    hasMore,
    fetchNextPage,
    fetchPage,
<<<<<<< HEAD
=======
    fetchClientsMetrics,
>>>>>>> feature/migrate-types-to-fastapi
    addClient,
    updateClient,
    deleteCliente,
    setError,
    metrics,
    reActiveCliente,
    clientsName,
  } as const;
}

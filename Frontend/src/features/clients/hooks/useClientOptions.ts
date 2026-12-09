import i18n from "@/i18n";
import { useCallback, useEffect, useState } from "react";
import { clientService } from "../service/clientService";
import { TClientOption } from "./useClients";

export function useClientOptions() {
  const [options, setOptions] = useState<TClientOption[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      setOptions(await clientService.getOptions());
    } catch (err: any) {
      setError(err.message ?? i18n.t("errors.loadClients"));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  return { options, loading, error, reload } as const;
}

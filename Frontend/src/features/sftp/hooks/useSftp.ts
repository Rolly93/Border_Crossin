import { useCallback, useState } from "react";
import { ISftpConfiguration } from "@/features/clients/types/Cliente";
<<<<<<< HEAD
=======
import { getErrorMessage } from "@/components/utils/errorMessage";
>>>>>>> feature/migrate-types-to-fastapi
import { sftpService } from "../service/sftpService";
import { ISftpTestResult } from "../types/ISftpSend";


export function useSftp() {
  const [sftpConfig, setSftpConfig] = useState<ISftpConfiguration | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)

  const getSftpConfig = useCallback(async (id: number) => {
    try {
      setLoading(true)
      setError(null)

      const config = await sftpService.getConnection(id)

      setSftpConfig(config)
      return config
    } catch (er: any) {
<<<<<<< HEAD
      setError(er.message);
=======
      setError(getErrorMessage(er, "No se pudo cargar la configuración"));
>>>>>>> feature/migrate-types-to-fastapi
      setSftpConfig(null)

    } finally {
      setLoading(false)
    }
  }, [])

  const updateSftpConfig = async (sftpConfig: ISftpConfiguration) => {
    const stfpId = sftpConfig.id!
    try {
      const update = await sftpService.update(stfpId, sftpConfig)

      setSftpConfig(update);
      return update
<<<<<<< HEAD
    } catch (error: any) {
      setError(error.message || "Error updating configuration");
      throw error;
=======
>>>>>>> feature/migrate-types-to-fastapi
    } finally {
      setLoading(false);
    }
  }

  const createSftpConfig = async (newSftp: ISftpConfiguration): Promise<ISftpConfiguration> => {
    const createNewSftp = await sftpService.insert(newSftp)

    setSftpConfig(createNewSftp);
    return createNewSftp;
  }

  const deleteSftpConfig = async (id: number): Promise<void> => {
    await sftpService.delete(id)
    setSftpConfig(null)
  }

  // Tras una prueba exitosa se recarga para mostrar la huella guardada.
  const testSftpConfig = async (config: ISftpConfiguration): Promise<ISftpTestResult> => {
    const result = await sftpService.testConnection(config.id!)
    if (result.ok) {
      setSftpConfig({ ...config, host_key_fingerprint: result.fingerprint })
    }
    return result
  }

  return {
    sftpConfig,
    getSftpConfig,
    updateSftpConfig,
    createSftpConfig,
    deleteSftpConfig,
    testSftpConfig,
    loading,
    error,
  };
}

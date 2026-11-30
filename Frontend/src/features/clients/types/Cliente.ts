import { SftpSendStatus, ISftpSend, SftpSendFilters } from '@/features/sftp/types/ISftpSend';
import { components } from "@/types/api";


export interface IClientCard {
    total: number;
    title: string;
    context: string;
}

// Request body is SftpConfigIn; the response fields mirror backend SftpConfigOut,
// which is not exposed as a response_model, so api.d.ts doesn't include it.
export type ISftpConfiguration = components["schemas"]["SftpConfigIn"] & {
    id?: number;
    /** false = desactivada; guardarla la reactiva. */
    is_active?: boolean;
    /** Huella de la llave del servidor; null = falta "Probar conexión". */
    host_key_fingerprint?: string | null;
};

export type { ISftpSend, SftpSendFilters, SftpSendStatus };

export type ResendRequest = components["schemas"]["ResendRequest"];

import { components } from "@/types/api";

export type SftpSendStatus = "pending" | "sent" | "failed";

// GET /sftp/sends and POST /sftp/resend declare no response_model, so api.d.ts has no schema for them.
export interface ISftpSend {
  id: number;
  filename: string;
  status: SftpSendStatus;
  retries: number;
  sftp_log: string | null;
  sent_to: number;
  client_id: number;
  reference: string;
  shipment_event_id: number;
  last_attempt_at?: string | null;
}

export type ISftpTestResult = components["schemas"]["SftpTestResult"];

export interface ISftpFileStatus {
  filename: string;
  reference: string
  retries: number;
  status: SftpSendStatus;
  id: number;
  sftp_log: string | null;
  client_id: number;
  created_at: string



}

export interface SftpSendFilters {
  client_id?: number;
  reference?: string;
  status?: SftpSendStatus;
}

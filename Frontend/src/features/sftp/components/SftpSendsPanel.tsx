import { Alert, Badge, Button, Checkbox, Group, Loader, Select, Stack, Table, Text, TextInput, Title } from '@mantine/core';
import { useClientOptions } from '@/features/clients/hooks/useClientOptions';
import { MAX_AUTO_ATTEMPTS, useSftpSends } from '../hooks/useSftpSends';
import { ISftpSend, SftpSendStatus } from '../types/ISftpSend';
import { useMemo } from 'react';
import { useTranslation } from 'react-i18next';
import { SortableTh } from '@/components/table/SortableTh';
import { CellValue } from '@/components/table/tableView';
import { useTableView } from '@/components/table/useTableView';

const STATUS_OPTIONS = [
  { value: "", label: "sends.filter.all" },
  { value: "failed", label: "sends.filter.failed" },
  { value: "pending", label: "sends.filter.pending" },
  { value: "sent", label: "sends.filter.sent" },
] as const;
const STATUS_COLOR: Record<string, string> = { failed: "red", pending: "yellow", sent: "green" };
const STATUS_LABEL = {
  failed: "sends.status.failed",
  pending: "sends.status.pending",
  sent: "sends.status.sent",
} as const;
const statusLabelKey = (status: string) =>
  (STATUS_LABEL as Record<string, (typeof STATUS_LABEL)[keyof typeof STATUS_LABEL]>)[status];

type SendColumnKey = "filename" | "client" | "reference" | "status" | "retries" | "sftp_log";

const SEND_COLUMNS = [
  { key: "filename", label: "sends.columns.filename" },
  { key: "client", label: "sends.columns.client" },
  { key: "reference", label: "sends.columns.reference" },
  { key: "status", label: "sends.columns.status" },
  { key: "retries", label: "sends.columns.retries" },
  { key: "sftp_log", label: "sends.columns.lastError" },
] as const satisfies readonly { key: SendColumnKey; label: string }[];

// Sin búsqueda extra: el panel ya filtra en el backend por cliente, referencia y estado.
const noSearch = () => [];

export function SftpSendsPanel() {
  const { options: clients } = useClientOptions();
  const { t } = useTranslation();
  const { sends, loading, error, resending, filters, selection, retrySelected, retryFailed, failedCount } = useSftpSends();
  const clientNames = useMemo(() => new Map(clients.map((c) => [c.id, c.name])), [clients]);
  // Orden en el navegador sobre los envíos ya filtrados.
  const sortValues = useMemo<Record<SendColumnKey, (s: ISftpSend) => CellValue>>(
    () => ({
      filename: (s) => s.filename,
      client: (s) => clientNames.get(s.client_id) ?? String(s.client_id),
      reference: (s) => s.reference,
      status: (s) => (statusLabelKey(s.status) ? t(statusLabelKey(s.status)) : s.status),
      retries: (s) => s.retries,
      sftp_log: (s) => s.sftp_log,
    }),
    [clientNames, t],
  );
  const view = useTableView(sends, { sortValues, searchFields: noSearch });

  return (
    <Stack>
      <Title order={3}>{t("sends.title")}</Title>
      <Text size="sm" c="dimmed">
        {t("sends.description", { attempts: MAX_AUTO_ATTEMPTS })}
      </Text>

      <Group align="flex-end" grow>
        <Select
          label={t("sends.columns.client")}
          placeholder={t("sends.filter.all")}
          data={clients.map((c) => ({ value: String(c.id), label: c.name }))}
          value={filters.clientId}
          onChange={filters.setClientId}
          clearable
          searchable
        />

        <TextInput
          label={t("sends.columns.reference")}
          placeholder={t("sends.referencePlaceholder")}
          value={filters.reference}
          onChange={(e) => filters.setReference(e.currentTarget.value)}
        />
        <Select
          label={t("sends.columns.status")}
          data={STATUS_OPTIONS.map((o) => ({ value: o.value, label: t(o.label) }))}
          value={filters.status ?? ''}
          onChange={(value) => filters.setStatus((value as SftpSendStatus) || null)}
        />
      </Group>

      <Group justify="space-between">
        <Text size="sm">
          {t("sends.files", { count: sends.length })} ·{" "}
          {t("sends.selectedForRetry", { count: selection.selectedFailed.length })}
        </Text>
        <Group>
          <Button
            variant="light"
            onClick={retrySelected}
            disabled={selection.selectedFailed.length === 0 || resending}
            loading={resending}
          >
            {t("sends.retrySelected")}
          </Button>
          <Button
            color="red"
            onClick={retryFailed}
            disabled={failedCount === 0 || resending}
            loading={resending}
          >
            {t("sends.retryFailed")}
          </Button>
        </Group>
      </Group>

      {selection.skippedCount > 0 && (
        <Alert color="yellow">
          {t("sends.skipped", { count: selection.skippedCount })}
        </Alert>
      )}

      {error && <Alert color="red">{error}</Alert>}

      {loading ? (
        <Loader />
      ) : sends.length === 0 ? (
        <Text c="dimmed">{t("sends.empty")}</Text>
      ) : (
        <Table striped highlightOnHover>
          <Table.Thead>
            <Table.Tr>
              <Table.Th>
                <Checkbox
                  aria-label={t("common.selectAll")}
                  checked={selection.allSelected}
                  indeterminate={selection.someSelected}
                  onChange={selection.toggleAll}
                />
              </Table.Th>
              {SEND_COLUMNS.map((column) => (
                <SortableTh key={column.key} sortKey={column.key} sort={view.sort} onSort={view.toggleSort}>
                  {t(column.label)}
                </SortableTh>
              ))}
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {view.rows.map((send) => (
              <Table.Tr key={send.id}>
                <Table.Td>
                  <Checkbox
                    aria-label={t("common.selectItem", { name: send.filename })}
                    checked={selection.selected.has(send.id)}
                    onChange={() => selection.toggleOne(send.id)}
                  />
                </Table.Td>
                <Table.Td>{send.filename}</Table.Td>
                <Table.Td>{clientNames.get(send.client_id) ?? send.client_id}</Table.Td>
                <Table.Td>{send.reference}</Table.Td>
                <Table.Td>
                  <Badge color={STATUS_COLOR[send.status]} variant="light">
                    {statusLabelKey(send.status) ? t(statusLabelKey(send.status)) : send.status}
                  </Badge>
                </Table.Td>
                <Table.Td>{send.retries} / {MAX_AUTO_ATTEMPTS}</Table.Td>
                <Table.Td>
                  <Text size="sm" lineClamp={2} title={send.sftp_log ?? ""}>
                    {send.sftp_log ?? "—"}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ))}
          </Table.Tbody>
        </Table>
      )}
    </Stack>
  );
}

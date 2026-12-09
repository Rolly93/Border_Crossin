import { Table } from "@mantine/core";
import { AtmoAction } from "@/components/atoms/AtomActionIcon";
import { IconTrash, IconRefresh } from "@tabler/icons-react";
import { forwardRef } from "react";
import { useTranslation } from "react-i18next";
import { TClientResponse } from "../hooks/useClients";

interface ClientTableRowProps {
  cliente: TClientResponse;
  onClick: (client: TClientResponse) => void
  onDelete: (id: number) => void
  canManage: boolean
  onActivate: (id: number) => void
}


export const ClientTableRow = forwardRef<HTMLTableRowElement, ClientTableRowProps>(({ cliente, onClick, onDelete, onActivate, canManage }, ref) => {
  const emailCount = cliente.email?.length ?? 0;
  const { t } = useTranslation();

  return (
    <Table.Tr ref={ref} onClick={() => onClick(cliente)} style={{ cursor: 'pointer' }}>
      <Table.Td>{cliente.name}</Table.Td>
      <Table.Td>{cliente.phonenumber}</Table.Td>
      <Table.Td>{cliente.still_active ? t("common.active") : t("common.inactive")}</Table.Td>
      <Table.Td>{cliente.sftService ? t("common.yes") : t("common.no")}</Table.Td>
      <Table.Td>{cliente.emailService ? t("common.yes") : t("common.no")}</Table.Td>
      <Table.Td>{emailCount > 0 ? emailCount : t("common.na")}</Table.Td>
      <Table.Td>
        {canManage && <AtmoAction
          icon={IconTrash}
          color="red"
          variant="subtle"
          title={t("clients.deactivate")}
          onClick={(e) => {
            e.stopPropagation();
            onDelete(cliente.id);
          }}
        />}
        {canManage && <AtmoAction
          icon={IconRefresh}
          color="green"
          title={t("clients.reactivate")}
          onClick={(e) => {
            e.stopPropagation();
            onActivate(cliente.id)
          }} />}
      </Table.Td>
    </Table.Tr>

  )
})
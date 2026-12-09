import { ShipmentForm } from "@/features/shipments/components/ShipmentForm";
import { TShipmentCreateFormValues } from "@/features/shipments/types/Shipment";
import { Group, Modal, LoadingOverlay, Box } from "@mantine/core";
import { TableSearch } from "@/components/table/TableSearch";
import { useDisclosure } from "@mantine/hooks";
import { useTranslation } from "react-i18next";
import { AtomButton } from "../atoms/AtomButton";

interface HeadersProps {
  onAddShipment: (data: TShipmentCreateFormValues) => Promise<void>;
  isCreating: boolean;
  searchValue: string;
  onSearchChange: (value: string) => void;
}

export default function Headers({ onAddShipment, isCreating, searchValue, onSearchChange }: HeadersProps) {
  const [opened, { open, close }] = useDisclosure(false);
  const { t } = useTranslation();

  // Si onAddShipment lanza, el modal queda abierto y ShipmentForm muestra el error.
  const handleFormSubmit = async (data: TShipmentCreateFormValues) => {
    await onAddShipment(data);
    close();
  };

  return (
    <Group justify="space-between" gap="xl">
      <TableSearch
        placeholder={t("dashboard.searchPlaceholder")}
        value={searchValue}
        onChange={onSearchChange}
        style={{ flex: 1 }}
      />

      <AtomButton variant="default" onClick={open}>
        {t("common.buttons.newShipment")}
      </AtomButton>

      <Modal
        opened={opened}
        onClose={close}
        title={t("modal.titles.newShipment")}
        size="lg"
      >
        {/* Usamos pos="relative" prop de Mantine en lugar de un objeto style plano */}
        <Box pos="relative">
          <LoadingOverlay visible={isCreating} overlayProps={{ blur: 2 }} />

          <ShipmentForm onSubmit={handleFormSubmit} onCancel={close} opened={opened} />
        </Box>
      </Modal>
    </Group>
  );
}
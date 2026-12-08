/** @format */

<<<<<<< HEAD
import { Modal, LoadingOverlay, Box } from "@mantine/core";
=======
import { Modal, LoadingOverlay, Box, Group } from "@mantine/core";
import { IconBan } from "@tabler/icons-react";
import { AtomButton } from "@/components/atoms/AtomButton";
>>>>>>> feature/migrate-types-to-fastapi
import ShipmentUpdateForm from "./ShipmentUpdateForm";
import { useTranslation } from "react-i18next";
import { TShipmentResponse, TShipmentUpdate } from "../hooks/useShipments";

interface EmbarqueModalProps {
  opened: boolean;
  onClose: () => void;
  selectedElement: TShipmentResponse | null;
  onSubmit: (formData: TShipmentUpdate) => Promise<void>;
<<<<<<< HEAD
=======
  onRequestCancel: () => void;
>>>>>>> feature/migrate-types-to-fastapi
  loading: boolean;
}

export function EmbarqueModal({
  opened,
  onClose,
  selectedElement,
  onSubmit,
<<<<<<< HEAD
=======
  onRequestCancel,
>>>>>>> feature/migrate-types-to-fastapi
  loading,
}: EmbarqueModalProps) {
  const { t } = useTranslation();
  const SubmitShipment = async (formData: TShipmentUpdate) => {
    await onSubmit(formData);
  };
  return (
    <Modal
      opened={opened}
      onClose={onClose}
      title={
        selectedElement
          ? `${t("modal.titles.selectedTrailer")} ${selectedElement.service_type}`
          : "Form"
      }
      overlayProps={{ backgroundOpacity: 0.55, blur: 3 }}
      size="auto">
      <Box style={{ position: "relative", minHeight: 200 }}>
        <LoadingOverlay visible={loading} overlayProps={{ blur: 2 }} />

        {selectedElement && (
<<<<<<< HEAD
=======
          <Group justify="flex-end" mb="sm">
            <AtomButton
              variant="light"
              color="red"
              size="xs"
              leftSection={<IconBan size={14} />}
              onClick={onRequestCancel}>
              Cancelar embarque
            </AtomButton>
          </Group>
        )}
        {selectedElement && (
>>>>>>> feature/migrate-types-to-fastapi
          <ShipmentUpdateForm
            initialShipment={selectedElement}
            onSubmit={(updatedValues) => {
              SubmitShipment(updatedValues);
            }}
          />
        )}
      </Box>
    </Modal>
  );
}

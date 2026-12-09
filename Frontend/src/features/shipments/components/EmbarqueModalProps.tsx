/** @format */

import { Modal, LoadingOverlay, Box, Group } from "@mantine/core";
import { IconBan } from "@tabler/icons-react";
import { AtomButton } from "@/components/atoms/AtomButton";
import ShipmentUpdateForm from "./ShipmentUpdateForm";
import { useTranslation } from "react-i18next";
import { TShipmentResponse, TShipmentUpdate } from "../hooks/useShipments";

interface EmbarqueModalProps {
  opened: boolean;
  onClose: () => void;
  selectedElement: TShipmentResponse | null;
  onSubmit: (formData: TShipmentUpdate) => Promise<void>;
  onRequestCancel: () => void;
  loading: boolean;
}

export function EmbarqueModal({
  opened,
  onClose,
  selectedElement,
  onSubmit,
  onRequestCancel,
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
          ? t("shipments.editTitle", {
              tracking: selectedElement.tracking_number,
              type: t(`shipments.serviceTypes.${selectedElement.service_type}`),
            })
          : ""
      }
      overlayProps={{ backgroundOpacity: 0.55, blur: 3 }}
      size="auto">
      <Box style={{ position: "relative", minHeight: 200 }}>
        <LoadingOverlay visible={loading} overlayProps={{ blur: 2 }} />

        {selectedElement && (
          <Group justify="flex-end" mb="sm">
            <AtomButton
              variant="light"
              color="red"
              size="xs"
              leftSection={<IconBan size={14} />}
              onClick={onRequestCancel}>
              {t("shipments.cancel")}
            </AtomButton>
          </Group>
        )}
        {selectedElement && (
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

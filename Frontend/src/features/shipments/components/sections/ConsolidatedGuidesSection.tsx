/** @format */

import { Trans, useTranslation } from 'react-i18next';
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import {
  ActionIcon,
  Badge,
  Box,
  Button,
  Group,
  Modal,
  NumberInput,
  ScrollArea,
  Stack,
  Table,
  Text,
  TextInput,
} from "@mantine/core";
import { UseFormReturnType } from "@mantine/form";
import { useDisclosure } from "@mantine/hooks";
import { IconListDetails, IconPlus, IconTrash } from "@tabler/icons-react";
import { useState } from "react";

interface ConsolidatedGuideItem {
  id?: string | number;
  client_id?: number | string | null;
  guide_number: string;
  pieces: number;
  weight: number;
}

interface ConsolidatedGuidesSectionProps {
  form: UseFormReturnType<any>;
  disabled?: boolean;
  loading?:boolean
}

export function ConsolidatedGuidesSection({
  form,
  disabled = false,
  loading = false
}: ConsolidatedGuidesSectionProps) {
  const [opened, { open, close }] = useDisclosure(false);
  const [draftGuides, setDraftGuides] = useState<ConsolidatedGuideItem[]>([]);

  const values = form.getValues();
  const guides: ConsolidatedGuideItem[] = values.consolidate_guide ?? [];

  const totalPieces = guides.reduce(
    (acc, g) => acc + (Number(g?.pieces) || 0),
    0,
  );
  const totalWeight = guides.reduce(
    (acc, g) => acc + (Number(g?.weight) || 0),
    0,
  );

  const { t } = useTranslation();
  const handleOpenModal = () => {
    const initialDraft =
      guides.length > 0
        ? guides.map((g) => ({ ...g }))
        : [
            {
              client_id: values.cliente ?? null,
              guide_number: "",
              pieces: 1,
              weight: 0,
            },
          ];

    setDraftGuides(initialDraft);
    open();
  };

  const handleAddDraftGuide = () => {
    setDraftGuides((prev) => [
      ...prev,
      {
        client_id: values.cliente ?? null,
        guide_number: "",
        pieces: 1,
        weight: 0,
      },
    ]);
  };

  const handleUpdateDraftGuide = (
    index: number,
    field: keyof ConsolidatedGuideItem,
    value: string | number,
  ) => {
    setDraftGuides((prev) =>
      prev.map((item, idx) =>
        idx === index ? { ...item, [field]: value } : item,
      ),
    );
  };

  const handleRemoveDraftGuide = (index: number) => {
    setDraftGuides((prev) => prev.filter((_, idx) => idx !== index));
  };

  // Volcar los cambios del modal al formulario principal
  const handleSaveModal = () => {
    form.setFieldValue("consolidate_guide", draftGuides);
    close();
  };

  const draftTotalPieces = draftGuides.reduce(
    (acc, g) => acc + (Number(g?.pieces) || 0),
    0,
  );
  const draftTotalWeight = draftGuides.reduce(
    (acc, g) => acc + (Number(g?.weight) || 0),
    0,
  );

  return (
    <Stack gap="xs" w="100%">
      <Group justify="space-between" align="center">
        <Group gap="xs">
          <Badge variant="light" color="blue">
            {t("shipments.guides.summary", {
              pieces: totalPieces,
              weight: totalWeight.toFixed(2),
              count: guides.length,
            })}
          </Badge>
        </Group>

        {!disabled && (
          <Button
            type="button"
            variant="light"
            size="xs"
            leftSection={
              guides.length > 0 ? (
                <IconListDetails size={14} />
              ) : (
                <IconPlus size={14} />
              )
            }
            onClick={handleOpenModal}>
            {guides.length > 0 ? t("shipments.guides.manage") : t("shipments.guides.addMany")}
          </Button>
        )}
      </Group>

      {/* Tabla compacta con scroll en el formulario principal */}
      <ScrollArea.Autosize mah={200} type="auto" offsetScrollbars>
        <Table striped highlightOnHover withTableBorder withColumnBorders>
          <Table.Thead>
            <Table.Tr>
              <Table.Th w={50}>#</Table.Th>
              <Table.Th>{t("shipments.guides.number")}</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {loading ? (
              <TableSkeletonRows rows={2} columns={2} />
            ) : guides.length === 0 ? (
              <Table.Tr>
                <Table.Td colSpan={2}>
                  <Text size="xs" c="dimmed" ta="center" py="xs">
                    {t("shipments.guides.empty")}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              guides.map((g, index) => (
                <Table.Tr key={g?.id ?? index}>
                  <Table.Td>{index + 1}</Table.Td>
                  <Table.Td>{g?.guide_number || "—"}</Table.Td>
                </Table.Tr>
              ))
            )}
          </Table.Tbody>
        </Table>
      </ScrollArea.Autosize>

      {/* Modal con formulario completo de captura */}
      <Modal
        opened={opened}
        onClose={close}
        title={t("shipments.guides.modalTitle")}
        size="lg"
        centered>
        <Stack gap="md">
          <Group justify="space-between" align="center">
            <Text size="sm" c="dimmed">
              <Trans
                i18nKey="shipments.guides.total"
                values={{
                  count: draftGuides.length,
                  pieces: draftTotalPieces,
                  weight: draftTotalWeight.toFixed(2),
                }}
                components={{ strong: <strong /> }}
              />
            </Text>

            <Button
              type="button"
              variant="default"
              size="xs"
              leftSection={<IconPlus size={14} />}
              onClick={handleAddDraftGuide}>
              {t("shipments.guides.addOne")}
            </Button>
          </Group>

          <ScrollArea.Autosize mah={320} type="auto" offsetScrollbars>
            <Stack gap="sm" pr="xs">
              {draftGuides.map((guide, index) => (
                <Group
                  key={guide.id ?? index}
                  align="flex-end"
                  wrap="nowrap"
                  gap="sm">
                  <Box style={{ flex: 2 }}>
                    <TextInput
                      label={index === 0 ? t("shipments.guides.number") : undefined}
                      placeholder={t("shipments.guides.placeholder")}
                      required
                      value={guide.guide_number}
                      onChange={(e) =>
                        handleUpdateDraftGuide(
                          index,
                          "guide_number",
                          e.currentTarget.value,
                        )
                      }
                    />
                  </Box>

                  <Box w={110}>
                    <NumberInput
                      label={index === 0 ? t("shipments.guides.pieces") : undefined}
                      placeholder="1"
                      min={1}
                      value={guide.pieces}
                      onChange={(val) =>
                        handleUpdateDraftGuide(
                          index,
                          "pieces",
                          Number(val) || 1,
                        )
                      }
                    />
                  </Box>

                  <Box w={130}>
                    <NumberInput
                      label={index === 0 ? t("shipments.guides.weight") : undefined}
                      placeholder="0.00"
                      min={0}
                      decimalScale={2}
                      value={guide.weight}
                      onChange={(val) =>
                        handleUpdateDraftGuide(
                          index,
                          "weight",
                          Number(val) || 0,
                        )
                      }
                    />
                  </Box>

                  <ActionIcon
                    color="red"
                    variant="subtle"
                    mb={4}
                    onClick={() => handleRemoveDraftGuide(index)}
                    disabled={draftGuides.length <= 1}
                    title={t("shipments.guides.remove")}>
                    <IconTrash size={18} />
                  </ActionIcon>
                </Group>
              ))}
            </Stack>
          </ScrollArea.Autosize>

          <Group justify="flex-end" mt="sm">
            <Button type="button" variant="default" onClick={close}>
              {t("common.cancel")}
            </Button>
            <Button type="button" onClick={handleSaveModal}>
              {t("shipments.guides.save")}
            </Button>
          </Group>
        </Stack>
      </Modal>
    </Stack>
  );
}

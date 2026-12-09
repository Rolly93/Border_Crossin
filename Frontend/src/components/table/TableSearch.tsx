/** @format */

import { useTranslation } from 'react-i18next';
import { CloseButton, TextInput, TextInputProps } from "@mantine/core";
import { IconSearch } from "@tabler/icons-react";

interface TableSearchProps extends Omit<TextInputProps, "value" | "onChange"> {
  value: string;
  onChange: (value: string) => void;
}

/** Buscador de tabla con lupa y botón para limpiar. */
export function TableSearch({ value, onChange, ...props }: TableSearchProps) {
  const { t } = useTranslation();
  return (
    <TextInput
      leftSection={<IconSearch size={16} />}
      rightSection={
        value ? <CloseButton aria-label={t("common.clearSearch")} onClick={() => onChange("")} /> : null
      }
      maxLength={100}
      maw={420}
      {...props}
      value={value}
      onChange={(e) => onChange(e.currentTarget.value)}
    />
  );
}

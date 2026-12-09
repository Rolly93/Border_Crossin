import { SegmentedControl } from '@mantine/core';
import { useTranslation } from 'react-i18next';
import { currentLanguage, type Language } from '@/i18n';

/** Cambia el idioma de la interfaz (ES / EN). Se recuerda en este navegador. */
export function LanguageToggle() {
  const { i18n, t } = useTranslation();
  return (
    <SegmentedControl
      size="xs"
      radius="sm"
      aria-label={t('common.language')}
      value={currentLanguage()}
      onChange={(value) => void i18n.changeLanguage(value as Language)}
      data={[
        { value: 'es', label: 'ES' },
        { value: 'en', label: 'EN' },
      ]}
    />
  );
}

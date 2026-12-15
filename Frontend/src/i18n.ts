import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';
import dayjs from 'dayjs';
import 'dayjs/locale/es';

import translationEs from '@/locales/es/translation.json';
import translationEn from '@/locales/en/translation.json';

/**
 * Idiomas de la interfaz (solo frontend). Los textos viven en `locales/<idioma>/translation.json`;
 * los dos archivos deben tener las mismas llaves (lo revisa `locales/translation.test.ts`).
 * Los mensajes que vienen del servidor se muestran tal como llegan (en español).
 */
export const LANGUAGES = ['es', 'en'] as const;
export type Language = (typeof LANGUAGES)[number];

export const resources = {
  es: { translation: translationEs },
  en: { translation: translationEn },
} as const;

/** Idioma actual reducido a 'es' | 'en' (ej. 'en-US' -> 'en'). */
export function currentLanguage(): Language {
  return i18n.resolvedLanguage === 'en' ? 'en' : 'es';
}

function applyLanguage(lng: string) {
  const lang = lng.startsWith('en') ? 'en' : 'es';
  dayjs.locale(lang);
  if (typeof document !== 'undefined') {
    document.documentElement.lang = lang;
  }
}

i18n.on('languageChanged', applyLanguage);

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    supportedLngs: LANGUAGES,
    nonExplicitSupportedLngs: true,
    load: 'languageOnly',
    fallbackLng: 'es',
    interpolation: {
      escapeValue: false,
    },
    detection: {
      // ?lng=en|es: XBorder Desktop abre la app en el idioma elegido en su ventana de bienvenida
      // (y al cambiarlo desde el ícono); queda guardado en localStorage como el selector ES/EN.
      order: ['querystring', 'localStorage', 'navigator'],
      lookupQuerystring: 'lng',
      caches: ['localStorage'],
    },
  });

applyLanguage(i18n.resolvedLanguage ?? 'es');

export default i18n;

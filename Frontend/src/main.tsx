/** @format */

import type { ReactNode } from "react";
import ReactDOM from "react-dom/client";
import { MantineProvider } from "@mantine/core";
import { DatesProvider } from "@mantine/dates";
import { QueryClientProvider } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { theme } from "./theme";
import App from "./App";
import { currentLanguage } from "./i18n";
import { queryClient } from "./service/queryClient";
import '@mantine/dates/styles.css';

import "./styles/fonts.css";

async function enableMocking() {
  const mock_vite = import.meta.env.VITE_USE_MOCK;

  if (mock_vite !== "true") {
    return;
  }
  const { worker } = await import("./mocks/browser");
  await worker.start({ onUnhandledRequest: "bypass" });
}

/** Calendarios (meses y días) en el idioma elegido. */
function LocalizedDates({ children }: { children: ReactNode }) {
  useTranslation(); // vuelve a pintar al cambiar de idioma
  return <DatesProvider settings={{ locale: currentLanguage() }}>{children}</DatesProvider>;
}

enableMocking().then(() => {
  ReactDOM.createRoot(document.getElementById("root")!).render(
    <QueryClientProvider client={queryClient}>
      <MantineProvider theme={theme}>
        <LocalizedDates>
          <App />
        </LocalizedDates>
      </MantineProvider>
    </QueryClientProvider>,
  );
});

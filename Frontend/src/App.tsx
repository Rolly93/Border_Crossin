/** @format */

import "@mantine/core/styles.css";
import "@mantine/notifications/styles.css";
import { Router } from "./Router";
import { Notifications } from "@mantine/notifications";
import { EnvironmentBanner } from "./components/ui/EnvironmentBanner";

export default function App() {
  return (
    <>
      <Notifications />
      <Router />
      <EnvironmentBanner />
    </>
  );
}

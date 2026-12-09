/** @format */

import i18n from "@/i18n";
import {
  Alert,
  Code,
  Divider,
  Drawer,
  Group,
  LoadingOverlay,
  Modal,
  Stack,
  Text,
  Title,
} from "@mantine/core";
import { ISftpTestResult } from "@/features/sftp/types/ISftpSend";
import { useForm } from "@mantine/form";
import { AtomTextInput } from "../atoms/AtomTextInput";
import { useSftp } from "@/features/sftp/hooks/useSftp";
import { useEffect, useState } from "react";
import { Trans, useTranslation } from "react-i18next";
import { ISftpConfiguration } from "@/features/clients/types/Cliente";
import { AtomButton } from "../atoms/AtomButton";
import { getErrorMessage } from "../utils/errorMessage";
import { useAuth } from "@/features/login/context/AuthContext";

interface IsftModalProps {
  opened: boolean;
  onClose: () => void;
  clientId: number | undefined;
}

export type SftpFormValues = {
  username: string;
  password: string;
  port: string;
  host: string;
  root_folder: string;
  remote_folder: string;
};

interface SftpFromsProps {
  initialData: Partial<ISftpConfiguration>;
  onSubmit: (values: SftpFormValues) => Promise<void> | void;
  onDelete?: () => Promise<void> | void;
  canEdit: boolean;
}

const DEFAULT_SFTP_CONFIG: Partial<ISftpConfiguration> = {
  username: "",
  password: "",
  port: undefined,
  host: "",
  root_folder: "",
  remote_folder: "",
};

export default function SftModal({
  opened,
  onClose,
  clientId,
}: IsftModalProps) {
  // Alta, cambios y baja son solo de administrador; el CSR solo consulta.
  const { isAdmin } = useAuth();
  const { t } = useTranslation();
  const {
    sftpConfig,
    getSftpConfig,
    error,
    loading,
    updateSftpConfig,
    createSftpConfig,
    deleteSftpConfig,
    testSftpConfig,
  } = useSftp();
  const [localError, setLocalError] = useState<string | null>(null);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState<ISftpTestResult | null>(null);
  const [confirmDelete, setConfirmDelete] = useState(false);

  useEffect(() => {
    if (opened && clientId !== undefined) {
      setLocalError(null);
      setTestResult(null);
      getSftpConfig(clientId);
    }
  }, [opened, clientId, getSftpConfig]);

  const isInactive = sftpConfig?.is_active === false;
  const canTest = isAdmin && Boolean(sftpConfig?.id) && !isInactive;

  const handleTest = async () => {
    if (!sftpConfig?.id) {
      return;
    }
    setTesting(true);
    setTestResult(null);
    try {
      setTestResult(await testSftpConfig(sftpConfig));
    } catch (err) {
      setTestResult({
        ok: false,
        message: getErrorMessage(err, i18n.t("errors.testConnection")),
        fingerprint: null,
      });
    } finally {
      setTesting(false);
    }
  };

  const handelDelete = async () => {
    if (!sftpConfig?.id) {
      return;
    }
    setConfirmDelete(false);
    try {
      await deleteSftpConfig(sftpConfig.id);
      onClose();
    } catch (err: any) {
      setLocalError(getErrorMessage(err, i18n.t("errors.delete")));
    }
  };

  const handelSubmit = async (values: SftpFormValues) => {
    const payload: ISftpConfiguration = {
      id: sftpConfig?.id || undefined,
      idClient: Number(clientId),
      host: values.host.trim(),
      port: Number(values.port),
      username: values.username.trim(),
      password: values.password,
      root_folder: values.root_folder.trim(),
      remote_folder: values.remote_folder.trim(),
    };
    setLocalError(null);
    try {
      const saved = sftpConfig?.id
        ? await updateSftpConfig(payload)
        : await createSftpConfig(payload);
      if (!saved.host_key_fingerprint) {
        // Sin verificar no se envía nada: se deja abierto para probar la conexión.
        setTestResult({
          ok: true,
          message: i18n.t("sftp.savedTestNext"),
          fingerprint: null,
        });
        return;
      }
      onClose();
    } catch (err: any) {
      setLocalError(getErrorMessage(err, i18n.t("errors.save")));
    }
  };

  return (
    <Drawer offset={8} radius="md" opened={opened} onClose={onClose}>
      <LoadingOverlay
        visible={loading}
        zIndex={1000}
        overlayProps={{ radius: "sm", blur: 2 }}
      />

      {(error || localError) && (
        <div style={{ color: "red", marginBottom: 12 }}>
          {localError || error}
        </div>
      )}

      {!loading && isInactive && (
        <Alert color="yellow" mb="md" title={t("sftp.inactiveTitle")}>
          {t("sftp.inactiveDetail")}
        </Alert>
      )}

      {!loading && (
        <SftpForm
          key={`${clientId}-${sftpConfig?.id || "empty"}-${sftpConfig?.is_active}`}
          initialData={sftpConfig || DEFAULT_SFTP_CONFIG}
          onSubmit={handelSubmit}
          onDelete={isInactive ? undefined : () => setConfirmDelete(true)}
          canEdit={isAdmin}
        />
      )}

      <Modal opened={confirmDelete} onClose={() => setConfirmDelete(false)} title={t("sftp.deactivateTitle")} centered>
        <Stack gap="sm">
          <Text size="sm">{t("sftp.deactivateDetail")}</Text>
          <Group justify="flex-end">
            <AtomButton variant="default" onClick={() => setConfirmDelete(false)}>
              {t("common.cancel")}
            </AtomButton>
            <AtomButton color="red" onClick={handelDelete}>
              {t("sftp.deactivate")}
            </AtomButton>
          </Group>
        </Stack>
      </Modal>

      {!loading && canTest && (
        <Stack gap="xs" mt="xl">
          <Divider label={t("sftp.verifyTitle")} labelPosition="left" />
          <Text size="sm" c="dimmed">
            {sftpConfig?.host_key_fingerprint ? (
              <Trans
                i18nKey="sftp.verifiedKey"
                values={{ fingerprint: sftpConfig.host_key_fingerprint }}
                components={{ code: <Code /> }}
              />
            ) : (
              t("sftp.notTested")
            )}
          </Text>
          <Group>
            <AtomButton variant="light" onClick={handleTest} loading={testing}>
              {t("sftp.test")}
            </AtomButton>
          </Group>
          {testResult && (
            <Alert color={testResult.ok ? "green" : "red"}>{testResult.message}</Alert>
          )}
        </Stack>
      )}
    </Drawer>
  );
}

function SftpForm({
  initialData,
  onSubmit,
  onDelete,
  canEdit,
}: SftpFromsProps) {
  const isEditMode = Boolean(initialData?.id);
  const { t } = useTranslation();
  const form = useForm<SftpFormValues>({
    mode: "uncontrolled",
    initialValues: {
      username: initialData.username || "",
      password: "",
      port: initialData.port ? String(initialData.port) : "",
      host: initialData.host || "",
      root_folder: initialData.root_folder || "",
      remote_folder: initialData.remote_folder || "",
    },
    validate: {
      username: (v) => (v.trim() ? null : t("sftp.errors.username")),
      password: (v) => (!isEditMode && !v ? t("sftp.errors.password") : null),
      port: (v) => {
        const n = Number(v);
        return Number.isInteger(n) && n >= 1 && n <= 65535
          ? null
          : t("sftp.errors.port");
      },
      host: (v) => {
        if (!v.trim()) {
          return t("sftp.errors.host");
        }
        if (/\s/.test(v) || v.includes("://") || v.includes("/")) {
          return t("sftp.errors.hostFormat");
        }
        return null;
      },
      root_folder: (v) => (v.trim() ? null : t("sftp.errors.rootFolder")),
      remote_folder: (v) => (v.trim() ? null : t("sftp.errors.remoteFolder")),
    },
  });

  return (
    <form
      onSubmit={form.onSubmit((values) => {
        onSubmit(values);
      })}
      noValidate>
      <Stack gap="xl">
        <Title order={2}>{t("sftp.formTitle")}</Title>
        {!canEdit && (
          <Text size="sm" c="dimmed">
            {t("sftp.readOnly")}
          </Text>
        )}
        <fieldset
          disabled={!canEdit}
          style={{ border: 0, margin: 0, padding: 0, minWidth: 0 }}>
          <Stack gap="xl">
            <AtomTextInput
              label={t("modal.labels.username")}
              placeholder={t("sftp.fields.usernamePlaceholder")}
              required
              {...form.getInputProps("username")}
            />
            <AtomTextInput
              label={t("modal.labels.password")}
              placeholder={
                isEditMode
                  ? t("sftp.fields.passwordKeep")
                  : t("sftp.fields.passwordPlaceholder")
              }
              type="password"
              required={!isEditMode}
              {...form.getInputProps("password")}
            />
            <AtomTextInput
              label={t("modal.labels.port")}
              placeholder="22"
              required
              {...form.getInputProps("port")}
            />
            <AtomTextInput
              label={t("modal.labels.host")}
              placeholder={t("sftp.fields.hostPlaceholder")}
              required
              {...form.getInputProps("host")}
            />
            <AtomTextInput
              label={t("sftp.fields.rootFolder")}
              placeholder="expeditors"
              description={t("sftp.fields.rootFolderHint")}
              required
              {...form.getInputProps("root_folder")}
            />
            <AtomTextInput
              label={t("sftp.fields.remoteFolder")}
              placeholder="/upload"
              required
              {...form.getInputProps("remote_folder")}
            />
            {canEdit && (
              <Group justify="flex-end" mt="xl">
                {isEditMode ? (
                  <AtomButton variant="outline" color="red" onClick={onDelete}>
                    {t("common.delete")}
                  </AtomButton>
                ) : (
                  <div />
                )}

                <AtomButton type="submit" color="teal">
                  {t("common.save")}
                </AtomButton>
              </Group>
            )}
          </Stack>
        </fieldset>
      </Stack>
    </form>
  );
}

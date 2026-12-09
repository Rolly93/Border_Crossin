import i18n from "@/i18n";
import { Modal, TextInput, Stack, Group, ScrollArea, Avatar, Text, SimpleGrid, Alert } from "@mantine/core";
import { useForm, isEmail } from "@mantine/form";
import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { IconMail, IconPlus, IconX } from "@tabler/icons-react";
import ActionCard from "../../../components/ui/ActionCard";
import { AtomButton } from "@/components/atoms/AtomButton";
import { AtmoAction } from "@/components/atoms/AtomActionIcon";
import { getErrorMessage, getFieldErrors } from "@/components/utils/errorMessage";
import { TClientResponse } from "../hooks/useClients";

interface ClienteModalProps {
    onSelectClient: TClientResponse | null;
    opened: boolean;
    onClose: () => void;
    /** Debe rechazar (throw) si el backend falla, para que el formulario muestre el error. */
    onSave: (data: any) => Promise<unknown>
}

export default function ClientModalProps({ onSelectClient, opened, onClose, onSave }: ClienteModalProps) {
    const { t } = useTranslation();
    const [newEmail, setNewEmail] = useState("");
    const [recipients, setRecipients] = useState<string[]>([]);
    const [emailError, setEmailError] = useState<string | null>(null);
    const [submitError, setSubmitError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const [service, setService] = useState({
        email: onSelectClient?.emailService,
    });

    const form = useForm({
        mode: 'uncontrolled',
        initialValues: {
            companyName: '',
            mainContact: '',
            phoneNumber: ''
        }
    });

    useEffect(() => {
        if (!opened) { return; }

        setNewEmail('');
        setEmailError(null);
        setSubmitError(null);
        form.clearErrors();

        if (onSelectClient) {
            form.setValues({
                companyName: onSelectClient.name || '',
                phoneNumber: onSelectClient.phonenumber || ''
            });
            const rawEmail = onSelectClient.email
            const loadedEmails = Array.isArray(rawEmail)
                ? rawEmail
                : rawEmail
                    ? [rawEmail]
                    : [];

            setRecipients(loadedEmails);
            setService({
                email: Boolean(onSelectClient.emailService),
            });
        }

        else {
            form.reset()
            setRecipients([]);
            setService({ email: false });
        }


    }, [opened, onSelectClient?.id]);



    const handleAddRecipient = () => {
        const validationError = isEmail(t('validation.email'))(newEmail);

        if (validationError) {
            setEmailError(typeof validationError === 'string' ? validationError : t('validation.email'));
            return;
        }

        if (recipients.includes(newEmail.trim())) {
            setEmailError(t("clients.emailDuplicate"));
            return;
        }

        if (newEmail.trim()) {
            setRecipients([...recipients, newEmail.trim()]);
            setNewEmail("");
            setEmailError(null);
        }
    };

    const handleRemoveRecipient = (emailToRemove: string) => {
        setRecipients(recipients.filter(email => email !== emailToRemove));
    };
    const handleSubmit = async (values: typeof form.values) => {

        if (!values.companyName.trim()) {
            form.setFieldError('companyName', t('validation.required'));
            return;
        }
        const finalData = {
            ...values,
            email: recipients,
            emailService: service.email
        };
        setSubmitError(null);
        setSubmitting(true);
        try {
            await onSave(finalData)
            onClose();
        } catch (err: any) {
            const { name, phonenumber, ...others } = getFieldErrors(err);
            form.setErrors({
                ...(name && { companyName: name }),
                ...(phonenumber && { phoneNumber: phonenumber }),
            });
            if ((!name && !phonenumber) || Object.keys(others).length > 0) {
                setSubmitError(getErrorMessage(err, i18n.t("errors.saveClient")));
            }
        } finally {
            setSubmitting(false);
        }
    };

    const toggleService = (key: keyof typeof service) => {
        setService((prev) => ({
            ...prev,
            [key]: !prev[key],
        }));

    };

    return (
        <>

            <Modal opened={opened} onClose={onClose} title={onSelectClient ? t("clients.edit") : t("clients.new")} size="lg">
                {submitError && (
                    <Alert color="red" mb="md" onClose={() => setSubmitError(null)} withCloseButton>
                        {submitError}
                    </Alert>
                )}
                <SimpleGrid cols={{ base: 1, sm: 2, lg: 2 }} spacing="md">

                    <ActionCard
                        title={t("clients.metrics.email")}
                        icon={<IconMail size={20} />}
                        color="yellow"
                        statusText={service.email ? t("common.active") : t("common.inactive")}
                        onToggle={() => { toggleService('email') }}
                        checked={service.email}

                    />

                </SimpleGrid>
                <form onSubmit={form.onSubmit(handleSubmit)}>
                    <Stack>
                        <TextInput
                            label={t("clients.fields.companyName")}
                            placeholder={t("clients.fields.companyNamePlaceholder")}
                            {...form.getInputProps('companyName')}
                        />

                        <TextInput
                            type="tel"
                            label={t("clients.fields.phone")}
                            placeholder="(__) __-____"
                            {...form.getInputProps('phoneNumber')}
                        />

                        <div>
                            <Text size="sm" fw={500} mb={4}>{t("clients.fields.recipients")} *</Text>
                            <Group align="flex-end">
                                <TextInput
                                    placeholder={t("clients.fields.emailPlaceholder")}
                                    style={{ flex: 1 }}
                                    value={newEmail}
                                    error={emailError}
                                    onChange={(e) => {
                                        setNewEmail(e.target.value);
                                        if (emailError) {
                                            setEmailError(null);
                                        }
                                    }}
                                    onKeyDown={(e) => {
                                        if (e.key === 'Enter') {
                                            e.preventDefault();
                                            handleAddRecipient();
                                        }
                                    }}
                                />
                                <AtomButton
                                    variant="default"
                                    leftSection={<IconPlus size={16} />}
                                    onClick={handleAddRecipient}
                                >
                                    {t("common.add")}
                                </AtomButton>
                            </Group>
                        </div>

                        <ScrollArea.Autosize mah={220} bd="1px solid var(--mantine-color-default-border)" p="xs">
                            <Stack gap="xs">
                                {recipients.length === 0 ? (
                                    <Text size="sm" c="dimmed" ta="center" py="sm">{t("clients.noRecipients")}</Text>
                                ) : (
                                    recipients.map((email, index) => {
                                        const initial = email.charAt(0).toUpperCase();
                                        return (
                                            <Group key={index} justify="space-between" py={4} px="xs" style={{ borderBottom: '1px solid var(--mantine-color-default-border)' }}>
                                                <Group>
                                                    <Avatar color="blue" radius="xl" size="sm">{initial}</Avatar>
                                                    <Text size="sm">{email}</Text>
                                                </Group>
                                                <AtmoAction variant="subtle"
                                                    color="gray"
                                                    onClick={() => handleRemoveRecipient(email)}
                                                    icon={IconX} />
                                            </Group>
                                        );
                                    })
                                )}
                            </Stack>
                        </ScrollArea.Autosize>

                        <Group justify="flex-end" mt="md">

                            <AtomButton variant="default" onClick={onClose}>{t("common.cancel")}</AtomButton>
                            <AtomButton type="submit" color="teal" loading={submitting}>{t("common.save")}</AtomButton>
                        </Group>
                    </Stack>
                </form>
            </Modal>
        </>
    );
}
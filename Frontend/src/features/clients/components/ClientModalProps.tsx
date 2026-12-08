import { Modal, TextInput, Stack, Group, ScrollArea, Avatar, Text, SimpleGrid, Alert } from "@mantine/core";
import { useForm, isEmail } from "@mantine/form";
import { useEffect, useState } from "react";
import { IconMail, IconPlus, IconX } from "@tabler/icons-react";
import ActionCard from "../../../components/ui/ActionCard";
import { AtomButton } from "@/components/atoms/AtomButton";
import { AtmoAction } from "@/components/atoms/AtomActionIcon";
<<<<<<< HEAD
=======
import { getErrorMessage, getFieldErrors } from "@/components/utils/errorMessage";
>>>>>>> feature/migrate-types-to-fastapi
import { TClientResponse } from "../hooks/useClients";

interface ClienteModalProps {
    onSelectClient: TClientResponse | null;
    opened: boolean;
    onClose: () => void;
<<<<<<< HEAD
    onSave: (data: any) => void
    onError?: string | null | string[];
    onSetError: (v: any) => void
}

export default function ClientModalProps({ onSelectClient, opened, onClose, onSave, onError, onSetError }: ClienteModalProps) {
    const [newEmail, setNewEmail] = useState("");
    const [recipients, setRecipients] = useState<string[]>([]);
    const [emailError, setEmailError] = useState<string | null>(null);
=======
    /** Debe rechazar (throw) si el backend falla, para que el formulario muestre el error. */
    onSave: (data: any) => Promise<unknown>
}

export default function ClientModalProps({ onSelectClient, opened, onClose, onSave }: ClienteModalProps) {
    const [newEmail, setNewEmail] = useState("");
    const [recipients, setRecipients] = useState<string[]>([]);
    const [emailError, setEmailError] = useState<string | null>(null);
    const [submitError, setSubmitError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
=======
        setSubmitError(null);
        form.clearErrors();
>>>>>>> feature/migrate-types-to-fastapi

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
        const validationError = isEmail('Invalid email')(newEmail);

        if (validationError) {
            setEmailError(typeof validationError === 'string' ? validationError : 'Invalid email');
            return;
        }

        if (recipients.includes(newEmail.trim())) {
            setEmailError("Este correo ya está agregado");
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

<<<<<<< HEAD
        if (!values.companyName) {
=======
        if (!values.companyName.trim()) {
            form.setFieldError('companyName', 'Requerido');
>>>>>>> feature/migrate-types-to-fastapi
            return;
        }
        const finalData = {
            ...values,
            email: recipients,
            emailService: service.email
        };
<<<<<<< HEAD
=======
        setSubmitError(null);
        setSubmitting(true);
>>>>>>> feature/migrate-types-to-fastapi
        try {
            await onSave(finalData)
            onClose();
        } catch (err: any) {
<<<<<<< HEAD
=======
            const { name, phonenumber, ...others } = getFieldErrors(err);
            form.setErrors({
                ...(name && { companyName: name }),
                ...(phonenumber && { phoneNumber: phonenumber }),
            });
            if ((!name && !phonenumber) || Object.keys(others).length > 0) {
                setSubmitError(getErrorMessage(err, "No se pudo guardar el cliente"));
            }
        } finally {
            setSubmitting(false);
>>>>>>> feature/migrate-types-to-fastapi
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

            <Modal opened={opened} onClose={onClose} title={onSelectClient ? "Editar Cliente" : "Nuevo Cliente"} size="lg">
<<<<<<< HEAD
                {onError && (
                    <Alert color="red" mb="md" onClose={() => onSetError(null)} withCloseButton>
                        {onError}
                    </Alert>
                )}                <SimpleGrid cols={{ base: 1, sm: 2, lg: 2 }} spacing="md">
=======
                {submitError && (
                    <Alert color="red" mb="md" onClose={() => setSubmitError(null)} withCloseButton>
                        {submitError}
                    </Alert>
                )}
                <SimpleGrid cols={{ base: 1, sm: 2, lg: 2 }} spacing="md">
>>>>>>> feature/migrate-types-to-fastapi

                    <ActionCard
                        title="Email Notification"
                        icon={<IconMail size={20} />}
                        color="yellow"
                        statusText={service.email ? "Activo" : "Inactivo"}
                        onToggle={() => { toggleService('email') }}
                        checked={service.email}

                    />

                </SimpleGrid>
                <form onSubmit={form.onSubmit(handleSubmit)}>
                    <Stack>
                        <TextInput
                            label="Company Name"
                            placeholder="Nombre de la empresa"
                            {...form.getInputProps('companyName')}
                        />

                        <TextInput
                            type="tel"
                            label="Phone Number"
                            placeholder="(__) __-____"
                            {...form.getInputProps('phoneNumber')}
                        />

                        <div>
                            <Text size="sm" fw={500} mb={4}>Add recipients *</Text>
                            <Group align="flex-end">
                                <TextInput
                                    placeholder="Type an email address"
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
                                    Add
                                </AtomButton>
                            </Group>
                        </div>

                        <ScrollArea.Autosize mah={220} bd="1px solid var(--mantine-color-default-border)" p="xs">
                            <Stack gap="xs">
                                {recipients.length === 0 ? (
                                    <Text size="sm" c="dimmed" ta="center" py="sm">No hay destinatarios agregados.</Text>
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

                            <AtomButton variant="default" onClick={onClose}>Cancel</AtomButton>
<<<<<<< HEAD
                            <AtomButton type="submit" color="teal">Save</AtomButton>
=======
                            <AtomButton type="submit" color="teal" loading={submitting}>Save</AtomButton>
>>>>>>> feature/migrate-types-to-fastapi
                        </Group>
                    </Stack>
                </form>
            </Modal>
        </>
    );
}
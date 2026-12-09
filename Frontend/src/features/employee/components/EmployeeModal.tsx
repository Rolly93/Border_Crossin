import { Alert, Checkbox, Group, Modal, PasswordInput, SegmentedControl, Stack, TextInput } from '@mantine/core';
import { DateInput } from '@mantine/dates';
import { useTranslation } from 'react-i18next';
import { AtomButton } from '@/components/atoms/AtomButton';
import { todayIso, useEmployeeForm } from '../hook/useEmployeeForm';
import { TEmployeeType } from '../hook/useEmployee';

interface EmployeeModalProps {
  opened: boolean;
  onClose: () => void;
  employeeForm: ReturnType<typeof useEmployeeForm>;
}

const TYPE_OPTIONS = [
  { value: "csr", label: "employees.types.csrLong" },
  { value: "operador", label: "employees.types.operatorLong" },
] as const satisfies readonly { value: TEmployeeType; label: string }[];

export function EmployeeModal({ opened, onClose, employeeForm }: EmployeeModalProps) {
  const { form, submit, submitError, submitting, clearSubmitError, isOperator, isEditing } = employeeForm;
  const { t } = useTranslation();

  const handleClose = () => {
    clearSubmitError();
    employeeForm.form.clearErrors();

    onClose();
  };

  return (
    <Modal opened={opened} onClose={handleClose} title={isEditing ? t('employees.edit') : t('employees.new')} centered size="lg">
      <form onSubmit={(e) => { e.preventDefault(); submit().then((res) => { if (res) { handleClose(); } }); }}>
        <Stack gap="sm">
          {submitError && (
            <Alert color="red" withCloseButton onClose={clearSubmitError}>
              {submitError}
            </Alert>
          )}

          <SegmentedControl
            fullWidth
            data={TYPE_OPTIONS.map((o) => ({ value: o.value, label: t(o.label) }))}
            disabled={isEditing}
            {...form.getInputProps('employeeType')}
          />

          <Group grow>
            <TextInput label={t('employees.fields.firstName')} required {...form.getInputProps('firstName')} />
            <TextInput label={t('employees.fields.lastName')} required {...form.getInputProps('lastName')} />
          </Group>

          <Group grow>
            <DateInput label={t('employees.fields.dateOfBirth')} required maxDate={todayIso()}
              {...form.getInputProps('dateOfBirth')} />
            <TextInput label="RFC" required style={{ textTransform: 'uppercase' }}
              {...form.getInputProps('rfc')} />
          </Group>

          {!isOperator && (
            <>
              <Group grow>
                <TextInput label={t('employees.fields.username')} required autoComplete="off" {...form.getInputProps('username')} />
                <TextInput label={t('employees.fields.email')} required type="email" {...form.getInputProps('email')} />
              </Group>
              <Group grow>
                <PasswordInput
                  label={t('employees.fields.password')}
                  required={!isEditing}
                  autoComplete="new-password"
                  description={isEditing ? t('employees.passwordKeep') : t('validation.minChars', { count: 8 })}
                  {...form.getInputProps('password')}
                />
                <PasswordInput
                  label={t('employees.fields.confirmPassword')}
                  required={!isEditing}
                  autoComplete="new-password"
                  {...form.getInputProps('confirmPassword')}
                />
              </Group>
              <Checkbox label={t('employees.isAdmin')}
                {...form.getInputProps('isAdmin', { type: 'checkbox' })} />
            </>
          )}

          {isOperator && (
            <Group grow>
              <TextInput label={t('employees.fields.licenseNumber')} required {...form.getInputProps('licenseNumber')} />
              <DateInput label={t('employees.fields.licenseExpiration')} required
                {...form.getInputProps('licenseExpiration')} />
              <TextInput label={t('employees.fields.gafet')} required maxLength={24} {...form.getInputProps('gafetId')} />
            </Group>
          )}

          <Group justify="flex-end" mt="md">
            <AtomButton variant="default" onClick={handleClose}>{t('common.cancel')}</AtomButton>
            <AtomButton type="submit" loading={submitting}>{t('common.save')}</AtomButton>
          </Group>
        </Stack>
      </form>
    </Modal>
  );
}
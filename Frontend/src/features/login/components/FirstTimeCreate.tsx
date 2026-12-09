import { useEffect, useState } from "react";
import { Container, Paper, Title, Text, Stack, Group, PasswordInput, TextInput, SegmentedControl, Alert } from "@mantine/core";
import { useNavigate } from "react-router-dom";
import { employeeService } from "@/features/employee/service/EmployeeService";
import { todayIso, useEmployeeForm } from "@/features/employee/hook/useEmployeeForm";
import { AtomButton } from "@/components/atoms/AtomButton";
import { DateInput } from "@mantine/dates";
import { useTranslation } from "react-i18next";

function FirstTimeLog() {
  const [isComplete, setIsComplete] = useState<boolean>(false);
  const navigate = useNavigate()
  const { t } = useTranslation();
  const employeeForm = useEmployeeForm({
    onSubmitAction: async (payload) => {

      // Directo al servicio: useEmployee pediría la lista, y aquí todavía no hay sesión.
      const newEmployee = await employeeService.createEmployee(payload);
      if (newEmployee) {

        setIsComplete(true);
      }

    }
  });
  const { form, submit, submitError, submitting, clearSubmitError } = employeeForm;

  useEffect(() => {
    form.setFieldValue("isAdmin", true);
  }, []);
  useEffect(() => {
    if (isComplete) {
      const timer = setTimeout(() => {
        navigate('/dashboard', { replace: true })
      }, 2000);
      return () => clearTimeout(timer)
    }
  }, [isComplete, navigate])
  return (
    <Container size="sm" py={50}>
      <Paper withBorder shadow="md" p="xl" radius="md">
        <Title order={2} ta="center" mb={5}>
          {t('firstTime.title')}
        </Title>
        <Text c="dimmed" size="sm" ta="center" mb={30}>
          {t('firstTime.subtitle')}
        </Text>
        {isComplete ? (<Text ta="center" fw={500} c="green" py="xl">
          {t('firstTime.done')}
        </Text>) : (<form onSubmit={(e) => { e.preventDefault(); submit(); }}>
          <Stack gap="sm">
            {submitError && (
              <Alert color="red" withCloseButton onClose={clearSubmitError}>
                {submitError}
              </Alert>
            )}

            {/* Form fields matching your unified form */}
            <SegmentedControl
              fullWidth
              data={[
                { value: "csr", label: t('employees.types.csrLong') },
              ]}
              {...form.getInputProps("employeeType")}
            />

            <Group grow>
              <TextInput label={t('employees.fields.firstName')} required {...form.getInputProps('firstName')} />
              <TextInput label={t('employees.fields.lastName')} required {...form.getInputProps('lastName')} />
            </Group>

            <Group grow>
              <DateInput label={t('employees.fields.dateOfBirth')} required maxDate={todayIso()} {...form.getInputProps('dateOfBirth')} />
              <TextInput label="RFC" required style={{ textTransform: 'uppercase' }} {...form.getInputProps('rfc')} />
            </Group>

            <>
              <Group grow>
                <TextInput label={t('employees.fields.username')} required autoComplete="off" {...form.getInputProps('username')} />
                <TextInput label={t('employees.fields.email')} required type="email" {...form.getInputProps('email')} />
              </Group>
              <Group grow>
                <PasswordInput label={t('employees.fields.password')} required autoComplete="new-password" {...form.getInputProps('password')} />
                <PasswordInput label={t('employees.fields.confirmPassword')} required autoComplete="new-password" {...form.getInputProps('confirmPassword')} />
              </Group>
            </>

            <Group justify="flex-end" mt="md">
              <AtomButton
                variant="default"
                onClick={() => navigate('/login')}
              >
                {t('common.cancel')}
              </AtomButton>
              <AtomButton type="submit" loading={submitting}>
                {t('firstTime.save')}
              </AtomButton>
            </Group>
          </Stack>
        </form>)}
      </Paper>
    </Container>
  );
}

export default FirstTimeLog;
import { useEffect, useState } from "react";
import { Container, Paper, Title, Text, Stack, Group, PasswordInput, TextInput, SegmentedControl, Alert } from "@mantine/core";
import { useNavigate } from "react-router-dom";
<<<<<<< HEAD
import { useEmployee } from "@/features/employee/hook/useEmployee";
import { useEmployeeForm } from "@/features/employee/hook/useEmployeeForm";
=======
import { employeeService } from "@/features/employee/service/EmployeeService";
import { todayIso, useEmployeeForm } from "@/features/employee/hook/useEmployeeForm";
>>>>>>> feature/migrate-types-to-fastapi
import { AtomButton } from "@/components/atoms/AtomButton";
import { DateInput } from "@mantine/dates";

function FirstTimeLog() {
  const [isComplete, setIsComplete] = useState<boolean>(false);
  const navigate = useNavigate()
<<<<<<< HEAD
  const { createEmployeeAccount } = useEmployee();
  const employeeForm = useEmployeeForm({
    onSubmitAction: async (payload) => {

      const newEmployee = await createEmployeeAccount(payload);
=======
  const employeeForm = useEmployeeForm({
    onSubmitAction: async (payload) => {

      // Directo al servicio: useEmployee pediría la lista, y aquí todavía no hay sesión.
      const newEmployee = await employeeService.createEmployee(payload);
>>>>>>> feature/migrate-types-to-fastapi
      if (newEmployee) {

        setIsComplete(true);
      }
<<<<<<< HEAD
      return newEmployee
=======
>>>>>>> feature/migrate-types-to-fastapi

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
          Initial System Setup
        </Title>
        <Text c="dimmed" size="sm" ta="center" mb={30}>
          Create the primary employee record and administrator account
        </Text>
        {isComplete ? (<Text ta="center" fw={500} c="green" py="xl">
          Setup complete! Rederecting to dashboard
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
<<<<<<< HEAD
                { value: "cargo", label: "C.S.R (Representante de Cuenta)" },
=======
                { value: "csr", label: "C.S.R (Representante de Cuenta)" },
>>>>>>> feature/migrate-types-to-fastapi
              ]}
              {...form.getInputProps("employeeType")}
            />

            <Group grow>
              <TextInput label="Nombre" required {...form.getInputProps('firstName')} />
              <TextInput label="Apellido" required {...form.getInputProps('lastName')} />
            </Group>

            <Group grow>
<<<<<<< HEAD
              <DateInput label="Fecha de nacimiento" required maxDate={new Date()} {...form.getInputProps('dateOfBirth')} />
=======
              <DateInput label="Fecha de nacimiento" required maxDate={todayIso()} {...form.getInputProps('dateOfBirth')} />
>>>>>>> feature/migrate-types-to-fastapi
              <TextInput label="RFC" required style={{ textTransform: 'uppercase' }} {...form.getInputProps('rfc')} />
            </Group>

            <>
              <Group grow>
                <TextInput label="Usuario" required autoComplete="off" {...form.getInputProps('username')} />
                <TextInput label="Correo" required type="email" {...form.getInputProps('email')} />
              </Group>
              <Group grow>
                <PasswordInput label="Contraseña" required autoComplete="new-password" {...form.getInputProps('password')} />
                <PasswordInput label="Confirmar contraseña" required autoComplete="new-password" {...form.getInputProps('confirmPassword')} />
              </Group>
            </>

            <Group justify="flex-end" mt="md">
              <AtomButton
                variant="default"
                onClick={() => navigate('/login')}
              >
                Cancelar
              </AtomButton>
              <AtomButton type="submit" loading={submitting}>
                Guardar y Continuar
              </AtomButton>
            </Group>
          </Stack>
        </form>)}
      </Paper>
    </Container>
  );
}

export default FirstTimeLog;
import { useTranslation } from 'react-i18next';
import { EmployeeTable } from '@/features/employee/components/EmployeeTable';
import { Container, Stack, Title, Text } from '@mantine/core';

function EmployeePage() {
  const { t } = useTranslation();
  return (
    <Container size="xl">
      <Stack gap="md" mb="lg">
        <Title order={3} fw={800} c="navy">
          {t('employees.title')}
        </Title>
        <Text size="sm" c="slate">
          {t('employees.subtitle')}
        </Text>
      </Stack>
      <EmployeeTable />
    </Container>
  );
}

export default EmployeePage;
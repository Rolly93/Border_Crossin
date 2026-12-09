import { useTranslation } from 'react-i18next';
import { Container, Stack, Title, Text } from '@mantine/core';
import { ClientTable } from '@/features/clients/components/ClienteTable';

function ClientsPage() {
  const { t } = useTranslation();
  return (
    <Container size="xl">
      <Stack gap="md" mb="lg">
        <Title order={3} fw={800} c="navy">
          {t('clients.title')}
        </Title>
        <Text size="sm" c="slate">
          {t('clients.subtitle')}
        </Text>
      </Stack>
      <ClientTable />
    </Container>
  );
}

export default ClientsPage;
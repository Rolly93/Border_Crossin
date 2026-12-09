import { useTranslation } from 'react-i18next';
import { Container, Stack, Title, Text } from '@mantine/core';
import { SftpSendsPanel } from '@/features/sftp/components/SftpSendsPanel';

function SftpSends() {
  const { t } = useTranslation();
  return (
    <Container size="xl">
      <Stack gap="md" mb="lg">
        <Title order={3} fw={800} c="navy">
          {t('sends.title')}
        </Title>
        <Text size="sm" c="slate">
          {t('sends.subtitle')}
        </Text>
      </Stack>
      <SftpSendsPanel />
    </Container>
  );
}

export default SftpSends;
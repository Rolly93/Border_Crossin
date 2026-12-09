import { useTranslation } from 'react-i18next';
import { Container, Stack, Title, Text } from '@mantine/core';
import { SftpClientList } from '@/features/sftp/components/SftpClientList';

function SftpConnection() {
  const { t } = useTranslation();
  return (
    <Container size="xl">
      <Stack gap="md" mb="lg">
        <Title order={3} fw={800} c="navy">
          {t('sftp.title')}
        </Title>
        <Text size="sm" c="slate">
          {t('sftp.subtitle')}
        </Text>
      </Stack>
      <SftpClientList />
    </Container>
  );
}

export default SftpConnection;
import { Container, Group, Text } from '@mantine/core';
import { useTranslation } from 'react-i18next';
import { LanguageToggle } from '@/components/LanguageToggle/LanguageToggle';
import { ContactEmail } from '@/components/Contact/ContactEmail';
import { LoginForm } from '../features/login/components/LoginForm';

function LoginPage() {
  const { t } = useTranslation();
  return (
    <Container size={420} my={40}>
      <Group justify="flex-end" mb="sm">
        <LanguageToggle />
      </Group>
      <LoginForm />
      <Text size="xs" c="dimmed" ta="center" mt="xl">
        {t('contact.loginCta')}{' '}
        <ContactEmail size="xs" />
      </Text>
    </Container>
  );
}

export default LoginPage;

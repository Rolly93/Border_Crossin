import { Container, Group } from '@mantine/core';
import { LanguageToggle } from '@/components/LanguageToggle/LanguageToggle';
import { LoginForm } from '../features/login/components/LoginForm';

function LoginPage() {
  return (
    <Container size={420} my={40}>
      <Group justify="flex-end" mb="sm">
        <LanguageToggle />
      </Group>
      <LoginForm />
    </Container>
  );
}

export default LoginPage;
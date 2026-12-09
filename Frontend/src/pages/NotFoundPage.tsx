import { Trans, useTranslation } from 'react-i18next';
import { Button, Code, Container, Group, Stack, Text, Title } from '@mantine/core';
import { IconArrowLeft, IconHome, IconTruck } from '@tabler/icons-react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '@/features/login/context/AuthContext';

function NotFoundPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const { t } = useTranslation();

  // Sin sesión, "inicio" es el login; con sesión, el dashboard.
  const homePath = isAuthenticated ? '/dashboard' : '/login';
  const homeLabel = isAuthenticated ? t('notFound.toDashboard') : t('notFound.toLogin');

  return (
    <Container size={520} py={80}>
      <Stack align="center" gap="md" ta="center">
        <div
          style={{
            width: 64,
            height: 64,
            borderRadius: 14,
            background:
              'linear-gradient(135deg, var(--mantine-color-navy-6), var(--mantine-color-navy-8))',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <IconTruck size={32} color="white" />
        </div>

        <Title order={1} fw={900} fz={72} c="navy" lh={1}>
          404
        </Title>
        <Title order={3} fw={700}>
          {t('notFound.title')}
        </Title>
        <Text c="slate" size="sm">
          <Trans i18nKey="notFound.detail" values={{ path: location.pathname }} components={{ code: <Code /> }} />
        </Text>

        <Group mt="md" gap="sm" justify="center">
          <Button
            variant="default"
            leftSection={<IconArrowLeft size={16} />}
            onClick={() => navigate(-1)}
          >
            {t('common.back')}
          </Button>
          <Button component={Link} to={homePath} replace leftSection={<IconHome size={16} />}>
            {homeLabel}
          </Button>
        </Group>
      </Stack>
    </Container>
  );
}

export default NotFoundPage;

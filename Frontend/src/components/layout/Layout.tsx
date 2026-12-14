import { AppShell, Burger, Group, Text, NavLink } from '@mantine/core';
import { useDisclosure } from '@mantine/hooks';
import { useEffect } from 'react';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import { useGlobalNotifications } from '@/features/notfications/hooks/useGlobalNotifications';
import { useTranslation } from 'react-i18next';
import { ColorSchemeToggle } from '../ColorSchemeToggle/ColorSchemeToggle';
import { LanguageToggle } from '../LanguageToggle/LanguageToggle';
import { AtomButton } from '../atoms/AtomButton';
import { useAuth } from '@/features/login/context/AuthContext';
import { useScacSetup } from '@/features/system/useScacSetup';
import { ScacSetupModal } from '../Modal/ScacSetupModal';
import { ServiceStatusBanner } from '@/features/system/ServiceStatusBanner';
import { UpdateBanner } from '@/features/system/UpdateBanner';
import { LanAddressButton } from '@/features/system/LanAddressButton';
import { ContactModal } from '../Contact/ContactModal';
import { IconTruck, IconBuilding, IconRoute, IconFileText, IconUsers, IconLogout, IconDashboard, IconHistory, IconMail } from '@tabler/icons-react';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'nav.dashboard', icon: IconDashboard },
  { to: '/history', label: 'nav.history', icon: IconHistory },
  { to: '/clients', label: 'nav.clients', icon: IconBuilding },
  { to: '/sftp_connection', label: 'nav.sftp', icon: IconRoute },
  { to: '/sftp_sends', label: 'nav.sends', icon: IconFileText },
  { to: '/employee', label: 'nav.employees', icon: IconUsers },
  { to: '/units', label: 'nav.units', icon: IconTruck },
] as const;

// Estilos limpios exclusivamente con propiedades en camelCase
const sectionLabelStyle = {
  fontSize: '0.65rem',
  fontWeight: 700,
  textTransform: 'uppercase' as const,
  letterSpacing: '0.08em',
  color: 'var(--mantine-color-dimmed)',
  marginBottom: '8px',
  paddingLeft: '8px',
};

export function Layout() {
  const [opened, { toggle, close }] = useDisclosure();
  const [contactOpened, contact] = useDisclosure(false);
  const location = useLocation();
  const { logout } = useAuth();
  const navigate = useNavigate();
  const { t } = useTranslation();

  useEffect(() => {
    close();
  }, [location, close]);

  useGlobalNotifications();
  const { needsSetup, saveScac } = useScacSetup();

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <AppShell
      header={{ height: 56 }}
      navbar={{
        width: { base: 260, sm: 280 },
        breakpoint: 'sm',
        collapsed: { mobile: !opened },
      }}
      padding="md"
    >
      <AppShell.Header>
        <Group h="100%" px="md" justify="space-between" gap="md">
          <Group gap="md">
            <Burger opened={opened} onClick={toggle} hiddenFrom="sm" size="sm" />
            <Text
              fw={800}
              fz="lg"
              c="amber"
              tt="uppercase"
              style={{ letterSpacing: '0.08em' }}
            >
              XBorder
            </Text>
          </Group>
          <Group gap="sm">
            <LanAddressButton />
            <LanguageToggle />
            <ColorSchemeToggle />
          </Group>
        </Group>
      </AppShell.Header>

      <AppShell.Navbar p="sm">
        <Text
          size="xs"
          fw={700}
          tt="uppercase"
          mb="sm"
          px="sm"
          style={sectionLabelStyle}
        >
          {t('nav.title')}
        </Text>

        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            component={Link}
            to={to}
            label={t(label)}
            leftSection={<Icon size={16} />}
            active={location.pathname === to}
            mb={2}
          />
        ))}

        <AppShell.Section
          pt="md"
          mt="md"
          style={{ borderTop: '1px solid var(--mantine-color-default-border)' }}
        >
          {/* "Sistema → Configuración" oculto para todos hasta decidir su uso (no tiene página). */}
          <NavLink
            component="button"
            label={t('nav.contact')}
            leftSection={<IconMail size={16} />}
            onClick={contact.open}
            c="dimmed"
            mb="xs"
          />
          <AtomButton
            variant="light"
            color="rose"
            leftSection={<IconLogout size={16} />}
            fullWidth
            onClick={handleLogout}
            size="sm"
          >
            {t('nav.logout')}
          </AtomButton>
        </AppShell.Section>

        <ScacSetupModal opened={needsSetup} onSave={saveScac} />
        <ContactModal opened={contactOpened} onClose={contact.close} />
      </AppShell.Navbar>

      <AppShell.Main>
        <ServiceStatusBanner />
        <UpdateBanner />
        <Outlet />
      </AppShell.Main>
    </AppShell>
  );
}
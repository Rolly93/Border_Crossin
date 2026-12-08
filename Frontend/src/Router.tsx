import { createBrowserRouter, Navigate, RouterProvider } from 'react-router-dom';
import { Layout } from './components/layout/Layout';
import { ProtectedRouter } from './features/login/components/ProtectedRoute';
import { AuthProvider } from './features/login/context/AuthContext';
import { Suspense, lazy } from 'react';
<<<<<<< HEAD
=======
import { RouteError } from '@/components/ui/RouteError';
>>>>>>> feature/migrate-types-to-fastapi
import { Loading } from '@/components/ui/Loading';

// Lazy load pages for code splitting
const DashBoard = lazy(() => import('./pages/DashBoard'));
<<<<<<< HEAD
=======
const ShipmentHistory = lazy(() => import('./pages/ShipmentHistory'));
>>>>>>> feature/migrate-types-to-fastapi
const SftpConnection = lazy(() => import('./pages/SftpConnection'));
const SftpSends = lazy(() => import('./pages/SftpSends'));
const ClientsPage = lazy(() => import('./pages/ClientsPage'));
const LoginPage = lazy(() => import('./pages/LoginPage'));
const FirstTimeLog = lazy(() => import('./features/login/components/FirstTimeCreate'));
const EmployeePage = lazy(() => import('./pages/EmployeePage'));
const UnitPage = lazy(() => import('./pages/UnitPage'));
const NotFoundPage = lazy(() => import('./pages/NotFoundPage'));

<<<<<<< HEAD
const router = createBrowserRouter([
=======
// Un solo errorElement para todas: una página que no cargó no tira la aplicación.
const router = createBrowserRouter([{ errorElement: <RouteError />, children: [
  {
    path: '/login',
    element: (
      <Suspense fallback={<Loading />}>
        <LoginPage />
      </Suspense>
    ),
  },
  {
    path: '/onetime',
    element: (
      <Suspense fallback={<Loading />}>
        <FirstTimeLog />
      </Suspense>
    ),
  },
>>>>>>> feature/migrate-types-to-fastapi
  {
    path: '/login',
    element: (
      <Suspense fallback={<Loading />}>
        <LoginPage />
      </Suspense>
    ),
  },
  {
    path: '/onetime',
    element: (
      <Suspense fallback={<Loading />}>
        <FirstTimeLog />
      </Suspense>
    ),
  },
  {
    path: '/',
    element: <ProtectedRouter />,
    children: [
      {
        element: <Layout />,
        children: [
          { index: true, element: <Navigate to="/dashboard" replace /> },
          {
            path: '/dashboard',
            element: (
              <Suspense fallback={<Loading />}>
                <DashBoard />
              </Suspense>
            ),
          },
          {
<<<<<<< HEAD
=======
            path: '/history',
            element: (
              <Suspense fallback={<Loading />}>
                <ShipmentHistory />
              </Suspense>
            ),
          },
          {
>>>>>>> feature/migrate-types-to-fastapi
            path: '/clients',
            element: (
              <Suspense fallback={<Loading />}>
                <ClientsPage />
              </Suspense>
            ),
          },
          {
            path: '/sftp_connection',
            element: (
              <Suspense fallback={<Loading />}>
                <SftpConnection />
              </Suspense>
            ),
          },
          {
            path: '/sftp_sends',
            element: (
              <Suspense fallback={<Loading />}>
                <SftpSends />
              </Suspense>
            ),
          },
          {
            path: '/employee',
            element: (
              <Suspense fallback={<Loading />}>
                <EmployeePage />
              </Suspense>
            ),
          },
          {
            path: '/units',
            element: (
              <Suspense fallback={<Loading />}>
                <UnitPage />
              </Suspense>
            ),
          },
        ],
      },
    ],
  },
  {
    // Cualquier ruta no declarada arriba (con o sin sesión).
    path: '*',
    element: (
      <Suspense fallback={<Loading />}>
        <NotFoundPage />
      </Suspense>
    ),
  },
<<<<<<< HEAD
]);
=======
] }]);
>>>>>>> feature/migrate-types-to-fastapi

export function Router() {
  return (
    <AuthProvider>
      <RouterProvider router={router} />
    </AuthProvider>
  );
}
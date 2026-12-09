import i18n from '@/i18n';
import { notifications } from '@mantine/notifications';

export const notify = {
  warning: (message: string, title = i18n.t('notify.warning')) => {
    notifications.show({
      title,
      message,
      color: 'yellow',
      autoClose: 4000,
    });
  },
  success: (message: string, title = i18n.t('notify.success')) => {
    notifications.show({
      title,
      message,
      color: 'green',
      autoClose: 3000,
    });
  },
  error: (message: string, title = i18n.t('notify.error')) => {
    notifications.show({
      title,
      message,
      color: 'red',
      autoClose: 5000,
    });
  },
};
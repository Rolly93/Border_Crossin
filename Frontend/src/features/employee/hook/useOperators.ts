import i18n from "@/i18n";
import { useEffect, useState } from "react";
import { getErrorMessage } from "@/components/utils/errorMessage";
import { employeeService } from "../service/EmployeeService";
import { TOperatorOption } from "./useEmployee";

/** Operadores activos, para elegir a quién se liga una unidad. */
export function useOperators(enabled: boolean) {
  const [operators, setOperators] = useState<TOperatorOption[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!enabled) {
      return;
    }
    let cancelled = false;
    setLoading(true);
    employeeService
      .getOperators()
      .then((rows) => {
        if (!cancelled) {
          setOperators(rows);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(getErrorMessage(err, i18n.t("errors.loadDrivers")));
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [enabled]);

  return { operators, loading, error } as const;
}

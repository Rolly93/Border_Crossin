/** @format */

import { Group, Table, Text, Title } from "@mantine/core";
import { IconPlus } from "@tabler/icons-react";
import { useRef, useCallback, useState } from "react";
import { useDisclosure } from "@mantine/hooks";
import { useTranslation } from "react-i18next";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
import { TableError } from "@/components/ui/TableError";
import { getErrorMessage } from "@/components/utils/errorMessage";
import { AtomButton } from "@/components/atoms/AtomButton";
import { useAuth } from "@/features/login/context/AuthContext";
import { SortableTh } from "@/components/table/SortableTh";
import { TableSearch } from "@/components/table/TableSearch";
import { CellValue } from "@/components/table/tableView";
import {
  useLoadRemainingPages,
  useTableView,
} from "@/components/table/useTableView";
import {
  TEmployeeBaseResponse,
  TEmployeeCreateUnion, TEmployeeCreateUnionResponse,
  TEmployeeType, useEmployee
} from "../hook/useEmployee";
import { useEmployeeForm } from "../hook/useEmployeeForm";
import { EmployeeTableRow } from "./EmployeeTableRow";
import { EmployeeModal } from "./EmployeeModal";


const DEFAULT_FORM_VALUES = {
  employeeType: "csr" as TEmployeeType,
  firstName: "",
  lastName: "",
  dateOfBirth: null as string | null,
  rfc: "",
  username: "",
  email: "",
  password: "",
  confirmPassword: "",
  isAdmin: false,
  licenseNumber: "",
  licenseExpiration: null as string | null,
  gafetId: "",
};

type EmployeeColumnKey = "firstName" | "lastName" | "role" | "hireDate" | "rfc";

const EMPLOYEE_SORT_VALUES: Record<
  EmployeeColumnKey,
  (e: TEmployeeBaseResponse) => CellValue
> = {
  firstName: (e) => e.firstName,
  lastName: (e) => e.lastName,
  role: (e) => e.role,
  hireDate: (e) => e.hireDate,
  rfc: (e) => e.rfc,
};

const EMPLOYEE_COLUMNS = [
  { key: "firstName", label: "employees.fields.firstName" },
  { key: "lastName", label: "employees.fields.lastName" },
  { key: "role", label: "employees.fields.role" },
  { key: "hireDate", label: "employees.fields.hireDate" },
  { key: "rfc", label: "employees.fields.rfc" },
] as const satisfies readonly { key: EmployeeColumnKey; label: string }[];

const employeeSearchFields = (e: TEmployeeBaseResponse): CellValue[] => [
  e.firstName,
  e.lastName,
  e.role,
  e.hireDate,
  e.rfc,
];

export function EmployeeTable() {
  const { isAdmin } = useAuth();
  const { t } = useTranslation();
  const {
    employeeData,
    loading,
    error,
    setError,
    hasMore,
    fetchPage,
    fetchNextPage,
    createEmployeeAccount,
    updateEmployee,
    getEmployeeData,
  } = useEmployee();
  const view = useTableView(employeeData, {
    sortValues: EMPLOYEE_SORT_VALUES,
    searchFields: employeeSearchFields,
  });
  // Al buscar u ordenar se traen las páginas que faltan (resultado completo).
  const completing = useLoadRemainingPages(view.active, {
    hasMore,
    loading,
    error,
    fetchNextPage,
  });

  const [modalOpened, { open: openModal, close: closeModal }] =
    useDisclosure(false);
  const [selectedEmployee, setSelectedEmployee] =
    useState<TEmployeeCreateUnionResponse | null>(null);
  const observer = useRef<IntersectionObserver | null>(null);

  const employeeForm = useEmployeeForm({
    initialEmployee: selectedEmployee,
    onSubmitAction: async (payload: TEmployeeCreateUnion | TEmployeeCreateUnionResponse, id) => {
      if (id) {
        return await updateEmployee(id, payload as TEmployeeCreateUnionResponse);
      }
      return await createEmployeeAccount(payload);
    },
    onSuccess: () => {
      // Refresh your table/data here if needed
    },
  });

  const handleOpenCreate = () => {
    setSelectedEmployee(null);

    employeeForm.form.setInitialValues(DEFAULT_FORM_VALUES);
    employeeForm.form.setValues(DEFAULT_FORM_VALUES);
    employeeForm.form.clearErrors();

    openModal();
  };

  const handleOpenEdit = async (employee: TEmployeeBaseResponse) => {
    setError(null);
    let employeeToEdit: TEmployeeCreateUnionResponse;
    try {
      employeeToEdit = await getEmployeeData(
        employee.id!,
        employee.role as TEmployeeType,
      );
    } catch (err) {
      // El formulario no llegó a abrirse: el error es de la tabla.
      setError(getErrorMessage(err, t("employees.openError")));
      return;
    }
    if (!employeeToEdit) {
      return;
    }

    const formValues = {
      ...DEFAULT_FORM_VALUES,
      employeeType: employeeToEdit.employeeType as TEmployeeType,
      firstName: employeeToEdit.firstName || "",
      lastName: employeeToEdit.lastName || "",
      dateOfBirth: employeeToEdit.dateOfBirth || null,
      rfc: employeeToEdit.rfc || "",
      ...(employeeToEdit.employeeType === "csr"
        ? {
            username: employeeToEdit.username || "",
            email: employeeToEdit.email || "",
            isAdmin: employeeToEdit.isAdmin || false,
          }
        : {
            licenseNumber: employeeToEdit.licenseNumber || "",
            licenseExpiration: employeeToEdit.licenseExpiration || null,
            gafetId: employeeToEdit.gafetId || "",
          }),
    };

    setSelectedEmployee(employeeToEdit);
    employeeForm.form.setInitialValues(formValues);
    employeeForm.form.setValues(formValues);
    employeeForm.form.clearErrors();

    openModal();
  };

  const lastElementRef = useCallback(
    (node: HTMLTableRowElement | null) => {
      if (loading || view.active) {
        return;
      }
      if (observer.current) {
        observer.current.disconnect();
      }

      observer.current = new IntersectionObserver((entries) => {
        if (entries[0].isIntersecting && hasMore) {
          fetchNextPage();
        }
      });
      if (node) {
        return observer.current.observe(node);
      }
    },
    [loading, hasMore, fetchNextPage, view.active],
  );

  return (
    <>
      <Group justify="space-between" mt="md">
        <Title order={3}>{t("employees.title")}</Title>
        {isAdmin && (
          <AtomButton
            leftSection={<IconPlus size={16} />}
            color="blue"
            onClick={handleOpenCreate}>
            {t("employees.new")}
          </AtomButton>
        )}
      </Group>

      <EmployeeModal
        opened={modalOpened}
        onClose={closeModal}
        employeeForm={employeeForm}
      />

      <TableSearch
        placeholder={t("employees.searchPlaceholder")}
        value={view.search}
        onChange={view.setSearch}
        mt="md"
      />

      <TableError
        error={error}
        onClose={() => setError(null)}
        onRetry={() => fetchPage(1)}
      />

      <Table.ScrollContainer minWidth={760} h={500}>
        <Table
          highlightOnHover
          horizontalSpacing="md"
          verticalSpacing="xs"
          miw={700}
          layout="fixed"
          stickyHeader
          mt={25}>
          <Table.Thead>
            <Table.Tr>
              {EMPLOYEE_COLUMNS.map((column) => (
                <SortableTh
                  key={column.key}
                  sortKey={column.key}
                  sort={view.sort}
                  onSort={view.toggleSort}>
                  {t(column.label)}
                </SortableTh>
              ))}
            </Table.Tr>
          </Table.Thead>

          <Table.Tbody>
            {completing || (loading && employeeData.length === 0) ? (
              <TableSkeletonRows rows={4} columns={5} />
            ) : view.rows.length === 0 && !loading ? (
              <Table.Tr>
                <Table.Td colSpan={5}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {view.searching
                      ? t("employees.noMatches")
                      : t("employees.empty")}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              view.rows.map((employee, index) => {
                const isLastElement = view.rows.length === index + 1;
                return (
                  <EmployeeTableRow
                    employee={employee}
                    ref={isLastElement ? lastElementRef : null}
                    key={employee.id}
                    onClick={isAdmin ? () => handleOpenEdit(employee) : undefined}
                  />
                );
              })
            )}
            {loading && !completing && employeeData.length > 0 && (
              <TableSkeletonRows rows={4} columns={5} />
            )}
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>
    </>
  );
}

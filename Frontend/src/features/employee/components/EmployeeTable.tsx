/** @format */

<<<<<<< HEAD
import { Group, Table, Title } from "@mantine/core";
=======
import { Group, Table, Text, Title } from "@mantine/core";
>>>>>>> feature/migrate-types-to-fastapi
import { IconPlus } from "@tabler/icons-react";
import { useRef, useCallback, useState } from "react";
import { useDisclosure } from "@mantine/hooks";
import { TableSkeletonRows } from "@/components/ui/TableSkeletonRows";
<<<<<<< HEAD
import { AtomButton } from "@/components/atoms/AtomButton";
import { useAuth } from "@/features/login/context/AuthContext";
import {
  TEmployeeBaseResponse,
  TEmployeeCreateUnion, TEmployeeCreateUnionResponse, TEmployeeDriverRequest,
  TEmployeeType, TEmployeeUserRequest, useEmployee
=======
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
>>>>>>> feature/migrate-types-to-fastapi
} from "../hook/useEmployee";
import { useEmployeeForm } from "../hook/useEmployeeForm";
import { EmployeeTableRow } from "./EmployeeTableRow";
import { EmployeeModal } from "./EmployeeModal";


const DEFAULT_FORM_VALUES = {
  employeeType: "csr" as TEmployeeType,
  firstName: "",
  lastName: "",
<<<<<<< HEAD
  dateOfBirth: null,
=======
  dateOfBirth: null as string | null,
>>>>>>> feature/migrate-types-to-fastapi
  rfc: "",
  username: "",
  email: "",
  password: "",
  confirmPassword: "",
  isAdmin: false,
  licenseNumber: "",
<<<<<<< HEAD
  licenseExpiration: null,
  gafetId: "",
};

function isUserResponse(
  employee: TEmployeeCreateUnion,
): employee is TEmployeeUserRequest {
  return "username" in employee;
}

function isDriverResponse(
  employee: TEmployeeCreateUnion,
): employee is TEmployeeDriverRequest {
  return "licenseNumber" in employee;
}
=======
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

const EMPLOYEE_COLUMNS: { key: EmployeeColumnKey; label: string }[] = [
  { key: "firstName", label: "Nombre" },
  { key: "lastName", label: "Apellido" },
  { key: "role", label: "Cargo" },
  { key: "hireDate", label: "Fecha de Ingreso" },
  { key: "rfc", label: "R.F.C" },
];

const employeeSearchFields = (e: TEmployeeBaseResponse): CellValue[] => [
  e.firstName,
  e.lastName,
  e.role,
  e.hireDate,
  e.rfc,
];
>>>>>>> feature/migrate-types-to-fastapi

export function EmployeeTable() {
  const { isAdmin } = useAuth();
  const {
    employeeData,
    loading,
<<<<<<< HEAD
    hasMore,
=======
    error,
    setError,
    hasMore,
    fetchPage,
>>>>>>> feature/migrate-types-to-fastapi
    fetchNextPage,
    createEmployeeAccount,
    updateEmployee,
    getEmployeeData,
  } = useEmployee();
<<<<<<< HEAD
=======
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
>>>>>>> feature/migrate-types-to-fastapi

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
<<<<<<< HEAD
    const employeeToEdit = await getEmployeeData(
      employee.id!,
      employee.role as TEmployeeType,
    );
=======
    setError(null);
    let employeeToEdit: TEmployeeCreateUnionResponse;
    try {
      employeeToEdit = await getEmployeeData(
        employee.id!,
        employee.role as TEmployeeType,
      );
    } catch (err) {
      // El formulario no llegó a abrirse: el error es de la tabla.
      setError(getErrorMessage(err, "No se pudo abrir el empleado"));
      return;
    }
>>>>>>> feature/migrate-types-to-fastapi
    if (!employeeToEdit) {
      return;
    }

    const formValues = {
<<<<<<< HEAD
      employeeType: (employeeToEdit.role === 'csr'
        ? "operador"
        : "csr") as TEmployeeType,

      firstName: employeeToEdit.firstName || "",
      lastName: employeeToEdit.lastName || "",
      dateOfBirth: employeeToEdit.dateOfBirth
        ? new Date(employeeToEdit.dateOfBirth)
        : null,
      rfc: employeeToEdit.rfc || "",
      username: isUserResponse(employeeToEdit)
        ? employeeToEdit.username || ""
        : "",
      email: (isUserResponse(employeeToEdit) && employeeToEdit.email) || "",
      password: "",
      confirmPassword: "",
      isAdmin: isUserResponse(employeeToEdit)
        ? employeeToEdit.isAdmin || false
        : false,
      licenseNumber: isDriverResponse(employeeToEdit)
        ? employeeToEdit.licenseNumber || ""
        : "",
      licenseExpiration:
        isDriverResponse(employeeToEdit) && employeeToEdit.licenseExpiration
          ? new Date(employeeToEdit.licenseExpiration)
          : null,
      gafetId: isDriverResponse(employeeToEdit)
        ? employeeToEdit.gafetId || ""
        : "",
    };

=======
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
>>>>>>> feature/migrate-types-to-fastapi
    employeeForm.form.setInitialValues(formValues);
    employeeForm.form.setValues(formValues);
    employeeForm.form.clearErrors();

    openModal();
  };

  const lastElementRef = useCallback(
    (node: HTMLTableRowElement | null) => {
<<<<<<< HEAD
      if (loading) {
=======
      if (loading || view.active) {
>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
    [loading, hasMore, fetchNextPage],
=======
    [loading, hasMore, fetchNextPage, view.active],
>>>>>>> feature/migrate-types-to-fastapi
  );

  return (
    <>
      <Group justify="space-between" mt="md">
        <Title order={3}>Empleados</Title>
        {isAdmin && (
          <AtomButton
            leftSection={<IconPlus size={16} />}
            color="blue"
            onClick={handleOpenCreate}>
            Nuevo empleado
          </AtomButton>
        )}
      </Group>

      <EmployeeModal
        opened={modalOpened}
        onClose={closeModal}
        employeeForm={employeeForm}
      />

<<<<<<< HEAD
=======
      <TableSearch
        placeholder="Buscar nombre, cargo, fecha o RFC..."
        value={view.search}
        onChange={view.setSearch}
        mt="md"
      />

      <TableError
        error={error}
        onClose={() => setError(null)}
        onRetry={() => fetchPage(1)}
      />

>>>>>>> feature/migrate-types-to-fastapi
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
<<<<<<< HEAD
              <Table.Th>Nombre</Table.Th>
              <Table.Th>Apellido</Table.Th>
              <Table.Th>Cargo</Table.Th>
              <Table.Th>Fecha de Ingreso</Table.Th>
              <Table.Th>R.F.C</Table.Th>
=======
              {EMPLOYEE_COLUMNS.map((column) => (
                <SortableTh
                  key={column.key}
                  sortKey={column.key}
                  sort={view.sort}
                  onSort={view.toggleSort}>
                  {column.label}
                </SortableTh>
              ))}
>>>>>>> feature/migrate-types-to-fastapi
            </Table.Tr>
          </Table.Thead>

          <Table.Tbody>
<<<<<<< HEAD
            {loading && employeeData.length === 0 ? (
              <TableSkeletonRows rows={4} columns={5} />
            ) : (
              employeeData.map((employee, index) => {
                const isLastElement = employeeData.length === index + 1;
=======
            {completing || (loading && employeeData.length === 0) ? (
              <TableSkeletonRows rows={4} columns={5} />
            ) : view.rows.length === 0 && !loading ? (
              <Table.Tr>
                <Table.Td colSpan={5}>
                  <Text size="sm" c="dimmed" ta="center" py="md">
                    {view.searching
                      ? "Ningún empleado coincide con la búsqueda."
                      : "No hay empleados registrados."}
                  </Text>
                </Table.Td>
              </Table.Tr>
            ) : (
              view.rows.map((employee, index) => {
                const isLastElement = view.rows.length === index + 1;
>>>>>>> feature/migrate-types-to-fastapi
                return (
                  <EmployeeTableRow
                    employee={employee}
                    ref={isLastElement ? lastElementRef : null}
                    key={employee.id}
<<<<<<< HEAD
                    onClick={() => handleOpenEdit(employee)}
=======
                    onClick={isAdmin ? () => handleOpenEdit(employee) : undefined}
>>>>>>> feature/migrate-types-to-fastapi
                  />
                );
              })
            )}
<<<<<<< HEAD
            {loading && <TableSkeletonRows rows={4} columns={5} />}
=======
            {loading && !completing && employeeData.length > 0 && (
              <TableSkeletonRows rows={4} columns={5} />
            )}
>>>>>>> feature/migrate-types-to-fastapi
          </Table.Tbody>
        </Table>
      </Table.ScrollContainer>
    </>
  );
}

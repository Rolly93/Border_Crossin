/** @format */

import { Table } from "@mantine/core";
import { forwardRef } from "react";
import { useTranslation } from "react-i18next";
import { TEmployeeBaseRequest } from "../hook/useEmployee";

interface EmployeeTableRowProps {
  employee: TEmployeeBaseRequest;
  /** Sin onClick (no administrador) la fila solo se consulta. */
  onClick?: (employee: TEmployeeBaseRequest) => void;
}

export const EmployeeTableRow = forwardRef<
  HTMLTableRowElement,
  EmployeeTableRowProps
>(({ employee, onClick }, ref) => {
  const { t } = useTranslation();
  const role =
    employee.role === "operador"
      ? t("employees.roles.operador")
      : employee.role === "csr"
        ? t("employees.roles.csr")
        : employee.role;
  return (
    <Table.Tr
      ref={ref}
      style={{ cursor: onClick ? "pointer" : undefined }}
      onClick={() => onClick?.(employee)}>
      <Table.Td>{employee.firstName}</Table.Td>
      <Table.Td>{employee.lastName}</Table.Td>
      <Table.Td>{role}</Table.Td>
      <Table.Td>{employee.hireDate}</Table.Td>
      <Table.Td>{employee.rfc}</Table.Td>
    </Table.Tr>
  );
});

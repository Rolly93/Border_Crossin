/** @format */

import { Table } from "@mantine/core";
import { forwardRef } from "react";
import { TEmployeeBaseRequest } from "../hook/useEmployee";

interface EmployeeTableRowProps {
  employee: TEmployeeBaseRequest;
<<<<<<< HEAD
  onClick: (employee: TEmployeeBaseRequest) => void;
=======
  /** Sin onClick (no administrador) la fila solo se consulta. */
  onClick?: (employee: TEmployeeBaseRequest) => void;
>>>>>>> feature/migrate-types-to-fastapi
}

export const EmployeeTableRow = forwardRef<
  HTMLTableRowElement,
  EmployeeTableRowProps
>(({ employee, onClick }, ref) => {
  return (
    <Table.Tr
      ref={ref}
<<<<<<< HEAD
      style={{ "cursor": "pointer" }}
      onClick={() => onClick(employee)}>
=======
      style={{ cursor: onClick ? "pointer" : undefined }}
      onClick={() => onClick?.(employee)}>
>>>>>>> feature/migrate-types-to-fastapi
      <Table.Td>{employee.firstName}</Table.Td>
      <Table.Td>{employee.lastName}</Table.Td>
      <Table.Td>{employee.role}</Table.Td>
      <Table.Td>{employee.hireDate}</Table.Td>
      <Table.Td>{employee.rfc}</Table.Td>
    </Table.Tr>
  );
});

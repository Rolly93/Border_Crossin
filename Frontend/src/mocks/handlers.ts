/** @format */

import { TClientResponse } from "@/features/clients/hooks/useClients";
import { ISftpConfiguration } from "@/features/clients/types/Cliente";
import { TEmployeeCreateUnionResponse } from "@/features/employee/hook/useEmployee";

import { ISftpFileStatus } from "@/features/sftp/types/ISftpSend";
import {
  TShipmentRequest,
  TShipmentResponse,
} from "@/features/shipments/hooks/useShipments";
<<<<<<< HEAD
import { TUnitStateOptions, TUnitType } from "@/features/unit/hook/useUnits";
import { http, HttpResponse, delay, PathParams } from "msw";

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000"; //http://127.0.0.1:8000
=======
import {
  ShipmentColumnKey,
  SortDirection,
  searchShipments,
  sortShipments,
} from "@/features/shipments/domain/shipmentColumns";
import { TUnitStateOptions, TUnitType } from "@/features/unit/hook/useUnits";
import { http, HttpResponse, delay, PathParams } from "msw";

// La misma dirección que usa axios; vacía = mismo origen.
const BASE_URL = import.meta.env.VITE_API_URL || "";
>>>>>>> feature/migrate-types-to-fastapi

// Type helpers for MSW
type JsonBody = Record<string, unknown>;

// Mock data
<<<<<<< HEAD
interface MockClient extends TClientResponse { }
=======
interface MockClient extends TClientResponse {}
>>>>>>> feature/migrate-types-to-fastapi

// Mismo contrato que GET /shipment/ (cliente = nombre, truck = número de unidad).
type MockShipment = TShipmentResponse;

interface MockSftpConfig extends ISftpConfiguration {
  is_active: boolean;
}

<<<<<<< HEAD
interface MockSftpSend extends ISftpFileStatus { }
=======
interface MockSftpSend extends ISftpFileStatus {}
>>>>>>> feature/migrate-types-to-fastapi

interface MockUnit {
  id: number;
  unitNumber: string;
  plates: string;
  status: TUnitStateOptions;
  tag: string;
  is_active: boolean;
  driver_id: number | null;
  typeUnit: TUnitType;
}

type MockEmployee = TEmployeeCreateUnionResponse;

const mockClients: TClientResponse[] = [
  {
    id: 1,
    name: "Expeditors",
    still_active: true,
    emailService: true,
    sftService: false,
    phonenumber: "867123456789",
    email: ["test@expeditros.com"],
  },
  {
    id: 2,
    name: "DHL",
    still_active: true,
    emailService: true,
    sftService: true,
    phonenumber: "867987654321",
    email: [],
  },
  {
    id: 3,
    name: "FedEx",
    still_active: false,
    emailService: false,
    sftService: false,
    phonenumber: "867741852963",
    email: ["test@fedex.com", "test2@fedex.com"],
  },
];

const mockShipments: MockShipment[] = [
  {
    id: 1,
    tracking_number: "TRK001",
    customer_tracking: "92B1234567",
    type_operation: "northbound",
    service_type: "trailer_53ft",
    cliente: "Expeditors",
    origen: "Nuevo Laredo",
    destination: "Laredo TX",
    truck: "TRUCK-001",
    assignation: "2026-01-15",
    trailer_number: "TRL-001",
    plates: "ABC-123",
    state: "TAMPS",
    seal: "SEAL-001",
    events: [
      { category: "pick_up", dateTime: "2026-01-15T08:00:00", notes: null },
      { category: "departure", dateTime: "2026-01-15T09:30:00", notes: null },
<<<<<<< HEAD
=======
      { category: "deliver", dateTime: "2026-01-15T14:10:00", notes: "J. Pérez" },
>>>>>>> feature/migrate-types-to-fastapi
    ],
  },
  {
    id: 2,
    tracking_number: "TRK002",
    customer_tracking: "12B7654321",
    type_operation: "southbound",
    service_type: "consolidated",
    cliente: "DHL",
    origen: "Laredo TX",
    destination: "Monterrey",
    truck: "TRUCK-002",
    assignation: "2026-01-16",
    consolidate_guide: [
      { id: 1, client_id: 2, guide_number: "GUIA-001", pieces: 3, weight: 120.5 },
    ],
    events: [],
  },
];

const today = () => new Date().toISOString().slice(0, 10);

// POST /shipment/create recibe el ID del cliente y el ID del operador en `truck`.
const toMockShipment = (id: number, body: TShipmentRequest): MockShipment => {
  const clientName =
    mockClients.find((c) => c.id === Number(body.cliente))?.name ?? String(body.cliente);
  const unitNumber =
    mockUnits.find((u) => u.driver_id === Number(body.truck))?.unitNumber ?? body.truck;
  const base = {
    id,
    tracking_number: body.tracking_number,
    customer_tracking: body.customer_tracking,
    type_operation: body.type_operation,
    cliente: clientName,
    origen: body.origen,
    destination: body.destination,
    truck: unitNumber,
    assignation: today(),
<<<<<<< HEAD
=======
    cfdi_uuid: body.cfdi_uuid?.trim().toUpperCase() || null,
>>>>>>> feature/migrate-types-to-fastapi
    events: [],
  };
  if (body.service_type === "consolidated") {
    return {
      ...base,
      service_type: "consolidated",
      consolidate_guide: body.consolidate_guide.map((g, index) => ({
        id: index + 1,
        client_id: g.client_id,
        guide_number: g.guide_number,
        pieces: g.pieces,
        weight: g.weight,
      })),
    };
  }
  return {
    ...base,
    service_type: "trailer_53ft",
    trailer_number: body.trailer_number,
    plates: body.plates,
    state: body.state,
    seal: body.seal,
  };
};

const mockSftpConfigs: MockSftpConfig[] = [
  {
    id: 1,
    idClient: 2,
    host: "sftp.dhl.com",
    port: 22,
    username: "dhl_user",
    root_folder: "/inbound",
    remote_folder: "/outbound",
    is_active: true,
    password: "",
  },
];

const mockSftpSends: MockSftpSend[] = [
  {
    id: 1,
    client_id: 1,
    filename: "RAYC_92B1234567_00215T_651.xml",
    reference: "92B1234567",
    status: "sent",
    created_at: "2026-01-15T10:00:00Z",
    retries: 0,
    sftp_log: "Success",
  },
  {
    id: 2,
    client_id: 2,
    filename: "DHL_651897.xml",
    reference: "REF002",
    status: "failed",
    created_at: "2026-01-16T10:00:00Z",
    retries: 3,
    sftp_log: "Connection timeout",
  },
];

const mockUnits: MockUnit[] = [
  {
    id: 1,
    driver_id: 3,
    unitNumber: "TRUCK-001",
    plates: "ABC-123",
    tag: "ANAM2022L0001T0000000001",
    is_active: true,
    status: "ACTIVA",
    typeUnit: "trailer_53ft",
  },

  {
    id: 2,
    driver_id: 4,
    unitNumber: "TRUCK-002",
    plates: "DEF-456",
    tag: "ANAM2022L0001T0000000001",
    is_active: true,
    status: "MANTENIMIENTO",
    typeUnit: "consolidated",
  },
];

const mockEmployees: MockEmployee[] = [
  {
    id: 1,
    firstName: "John",
    lastName: "Doe",
    email: "john@test.com",
<<<<<<< HEAD
    username: "test-admin",
    password: "test123456",
    isAdmin: true,
    role: "csr",
    rfc: "rfc32165181",
    dateOfBirth: "10/15/1993",
    hireDate: "10/15/2010",
=======
    username: "nld-rolando",
    password: "hunterX0369*",
    isAdmin: true,
    role: "csr",
    rfc: "rfc32165181",
    dateOfBirth: "1993-10-15",
    hireDate: "2010-10-15",
>>>>>>> feature/migrate-types-to-fastapi
    employeeType: "csr",
    stillEmployee: true,
  },

  {
    id: 2,
    firstName: "Jane",
    lastName: "Smith",
    email: "jane@test.com",
    username: "janesmith",
    password: "password123",
    isAdmin: false,
    role: "csr",
    rfc: "rfc3165161",
<<<<<<< HEAD
    hireDate: "10/15/2005",
    dateOfBirth: "11/20/1998",
=======
    hireDate: "2005-10-15",
    dateOfBirth: "1998-11-20",
>>>>>>> feature/migrate-types-to-fastapi
    employeeType: "csr",
    stillEmployee: true,
  },

  {
    id: 3,
    firstName: "Bob",
    lastName: "Martinez",
    role: "operador",
    rfc: "rfc3165161",
<<<<<<< HEAD
    hireDate: "10/15/2005",
    dateOfBirth: "11/20/1998",
=======
    hireDate: "2005-10-15",
    dateOfBirth: "1998-11-20",
>>>>>>> feature/migrate-types-to-fastapi
    employeeType: "operador",
    licenseNumber: "LIC-12345",
    licenseExpiration: "2030-01-01",
    gafetId: "ANAMGETR2025062500000001",
    stillEmployee: true,
  },

  {
    id: 4,
    firstName: "Pepe",
    lastName: "Sanchez",
    role: "operador",
    rfc: "rfc9876541",
<<<<<<< HEAD
    hireDate: "10/15/2005",
    dateOfBirth: "11/20/1998",
=======
    hireDate: "2005-10-15",
    dateOfBirth: "1998-11-20",
>>>>>>> feature/migrate-types-to-fastapi
    employeeType: "operador",
    licenseNumber: "LIC-12345",
    licenseExpiration: "2030-01-01",
    gafetId: "ANAMGETR2025062500000001",
    stillEmployee: true,
  },
];

// Simulated JWT tokens
const adminToken =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiaXNfYWRtaW4iOnRydWUsImVtYWlsIjoiYWRtaW5AdGVzdC5jb20ifQ.mock";
const rfcToken =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJYQVhYMDEwMTAxIiwiaXNfZmlyc3RfdGltZSI6dHJ1ZX0.mock";

// Helper to parse JSON body safely
async function getJsonBody(request: Request): Promise<JsonBody> {
  try {
    const body = await request.json();
    return (body ?? {}) as JsonBody;
  } catch {
    return {};
  }
}

// Helper to get path id safely
function getPathId(params: PathParams): string {
  const id = params.id;
  if (typeof id === "string") {
    return id;
  }
  if (Array.isArray(id)) {
    return id[0] ?? "";
  }
  return "";
}

export const handlers = [
  // Auth
  http.post(`${BASE_URL}/user/login`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const username = (body.username ?? "") as string;
    const password = (body.password ?? "") as string;

    const foundUser = mockEmployees.find((user) => {
      if ("username" in user && "password" in user) {
<<<<<<< HEAD
        console.log(user);

=======
>>>>>>> feature/migrate-types-to-fastapi
        return user.username === username && user.password === password;
      }
      return false;
    });

    if (foundUser) {
      if ("isAdmin" in foundUser && foundUser.isAdmin) {
        return HttpResponse.json({
          access_token: adminToken,
          isAdmin: true,
          token_type: "bearer",
          is_first_time: false,
        });
      }

      return HttpResponse.json({
        access_token: rfcToken,
        isAdmin: false,
        token_type: "bearer",
        is_first_time: false,
      });
    }

<<<<<<< HEAD
    console.log(username, password);

=======
>>>>>>> feature/migrate-types-to-fastapi
    return HttpResponse.json(
      { detail: "Invalid credentials" },
      { status: 401 },
    );
  }),

  http.post(`${BASE_URL}/user/create`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    return HttpResponse.json({
      status: "success",
      detail: "User created",
      email: body.email ?? "",
    });
  }),

  http.post(`${BASE_URL}/user/logout`, async () => {
    await delay(200);
    return HttpResponse.json({
      status: "success",
      detail: "Logged out successfully",
    });
  }),
  // Matches GET http://127.0.0.1:8000/client?page=1&limit=10
  http.get(`${BASE_URL}/client`, async ({ request }) => {
    await delay(300);
    const url = new URL(request.url);
    const page = parseInt(url.searchParams.get("page") || "1", 10);
    const limit = parseInt(url.searchParams.get("limit") || "10", 10);

    return HttpResponse.json({
      data: mockClients,
      page,
      limit,
      totalRecords: mockClients.length,
      hasNextPage: false,
    });
  }),

  http.get(`${BASE_URL}/client/by-operation`, async () => {
    await delay(300);
    return HttpResponse.json(
      mockClients
        .filter((c) => c.still_active)
        .map((c) => ({ id: c.id, name: c.name })),
    );
  }),

  http.get(
    `${BASE_URL}/client/:clientId/reference-rules`,
    async ({ params }) => {
      await delay(300);
      const clientId = parseInt(getPathId(params), 10);
      return HttpResponse.json([
        {
          id: 1,
          client_id: clientId,
          prefix: "REF",
          operation_type: "importacion",
          min_length: 5,
          max_length: 20,
        },
        {
          id: 2,
          client_id: clientId,
          prefix: "EXP",
          operation_type: "exportacion",
          min_length: 5,
          max_length: 20,
        },
      ]);
    },
  ),

  http.get(`${BASE_URL}/client/metrics`, async () => {
    await delay(300);
    return HttpResponse.json({
      totalClients: mockClients.length,
      activeClient: mockClients.filter((c) => c.still_active).length,
      emailService: mockClients.filter((c) => c.emailService).length,
      sftpService: mockClients.filter((c) => c.sftService).length,
    });
  }),

  http.post(`${BASE_URL}/client/create`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const newClient: MockClient = {
      id: mockClients.length + 1,
      name: (body.name ?? "") as string,
      still_active: true,
      emailService: false,
      sftService: false,
      phonenumber: "867-123456789",
    };
    mockClients.push(newClient);
    return HttpResponse.json({ id: newClient.id, name: newClient.name });
  }),

<<<<<<< HEAD
  http.put(`${BASE_URL}/client/update`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const url = new URL(request.url);
    const clientId = parseInt(url.searchParams.get("client_id") || "0", 10);
=======
  http.put(`${BASE_URL}/client/:id`, async ({ params, request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const clientId = parseInt(getPathId(params), 10);
>>>>>>> feature/migrate-types-to-fastapi
    const idx = mockClients.findIndex((c) => c.id === clientId);
    if (idx >= 0) {
      mockClients[idx] = { ...mockClients[idx], ...body } as MockClient;
      return HttpResponse.json(mockClients[idx]);
    }
    return HttpResponse.json({ detail: "Not found" }, { status: 404 });
  }),

  http.delete(`${BASE_URL}/client/delete/:id`, async ({ params }) => {
    await delay(500);
    const id = parseInt(getPathId(params), 10);
    const idx = mockClients.findIndex((c) => c.id === id);
    if (idx >= 0) {
<<<<<<< HEAD
      const deleted = mockClients.splice(idx, 1)[0];
      return HttpResponse.json(deleted);
=======
      // Igual que el backend: baja lógica, sin cuerpo.
      mockClients[idx].still_active = false;
      return HttpResponse.json(null);
>>>>>>> feature/migrate-types-to-fastapi
    }
    return HttpResponse.json({ detail: "Not found" }, { status: 404 });
  }),

  http.put(`${BASE_URL}/client/reactive/:id`, async ({ params }) => {
    await delay(500);
    const id = parseInt(getPathId(params), 10);
    const idx = mockClients.findIndex((c) => c.id === id);
    if (idx >= 0) {
      mockClients[idx].still_active = true;
      return HttpResponse.json(mockClients[idx]);
    }
    return HttpResponse.json({ detail: "Not found" }, { status: 404 });
  }),

  // Shipments
  http.get(`${BASE_URL}/shipment/`, async ({ request }) => {
    await delay(300);
    const url = new URL(request.url);
    const page = parseInt(url.searchParams.get("page") || "1", 10);
    const limit = parseInt(url.searchParams.get("limit") || "10", 10);
    const start = (page - 1) * limit;
<<<<<<< HEAD

    return HttpResponse.json({
      data: mockShipments.slice(start, start + limit),
      page,
      limit,
      totalRecords: mockShipments.length,
      hasNextPage: start + limit < mockShipments.length,
=======
    const active = mockShipments.filter((s) => !s.canceled_at);

    return HttpResponse.json({
      data: active.slice(start, start + limit),
      page,
      limit,
      totalRecords: active.length,
      hasNextPage: start + limit < active.length,
    });
  }),

  // Igual que el backend: cancela con motivo (5-255); 409 si ya estaba cancelado.
  http.patch(`${BASE_URL}/shipment/:id/delete`, async ({ params, request }) => {
    await delay(300);
    const body = (await getJsonBody(request)) as { reason?: string };
    const reason = (body.reason ?? "").trim();
    const shipment = mockShipments.find((s) => s.id === parseInt(getPathId(params), 10));
    if (!shipment) {
      return HttpResponse.json({ detail: "Not found" }, { status: 404 });
    }
    if (shipment.canceled_at) {
      return HttpResponse.json({ detail: "El embarque ya está cancelado" }, { status: 409 });
    }
    if (reason.length < 5 || reason.length > 255) {
      return HttpResponse.json(
        { detail: "El motivo debe tener entre 5 y 255 caracteres" },
        { status: 422 },
      );
    }
    shipment.cancel_reason = reason;
    shipment.canceled_at = new Date().toISOString();
    return new HttpResponse(null, { status: 202 });
  }),

  // Igual que GET /shipment/history.
  http.get(`${BASE_URL}/shipment/history`, async ({ request }) => {
    await delay(300);
    const url = new URL(request.url);
    const status = url.searchParams.get("status") || "delivered";
    const clientId = url.searchParams.get("client_id");
    const typeOperation = url.searchParams.get("type_operation");
    const dateFrom = url.searchParams.get("date_from");
    const dateTo = url.searchParams.get("date_to");
    const page = parseInt(url.searchParams.get("page") || "1", 10);
    const limit = parseInt(url.searchParams.get("limit") || "20", 10);
    const clientName = clientId
      ? mockClients.find((c) => c.id === Number(clientId))?.name
      : null;

    const filtered = mockShipments.filter((s) => {
      const delivered = (s.events ?? []).some((e) => e.category === "deliver");
      const day = (s.assignation ?? "").slice(0, 10);
      const canceled = Boolean(s.canceled_at);
      return (
        (status === "canceled"
          ? canceled
          : !canceled && delivered === (status === "delivered")) &&
        (!clientId || s.cliente === clientName) &&
        (!typeOperation || s.type_operation === typeOperation) &&
        (!dateFrom || day >= dateFrom) &&
        (!dateTo || day <= dateTo)
      );
    });
    // Búsqueda y orden como el backend (sobre todo el resultado, antes de paginar).
    const sortBy = url.searchParams.get("sort_by") as ShipmentColumnKey | null;
    const sortDir = (url.searchParams.get("sort_dir") || "desc") as SortDirection;
    const result = sortShipments(
      searchShipments(filtered, url.searchParams.get("q") || ""),
      sortBy ? { key: sortBy, direction: sortDir } : null,
    );
    const start = (page - 1) * limit;

    return HttpResponse.json({
      data: result.slice(start, start + limit),
      page,
      limit,
      totalRecords: result.length,
      hasNextPage: start + limit < result.length,
>>>>>>> feature/migrate-types-to-fastapi
    });
  }),

  http.get(`${BASE_URL}/client/all`, async () => {
    await delay(300);
    return HttpResponse.json(mockClients);
  }),

  // Igual que el backend: 201 sin cuerpo; 409 si el número de embarque ya existe.
  http.post(`${BASE_URL}/shipment/create`, async ({ request }) => {
    await delay(500);
    const body = (await getJsonBody(request)) as unknown as TShipmentRequest;
    if (mockShipments.some((s) => s.tracking_number === body.tracking_number)) {
      return HttpResponse.json(
        { detail: "Ese número de embarque ya existe" },
        { status: 409 },
      );
    }
    const nextId = Math.max(0, ...mockShipments.map((s) => s.id)) + 1;
    mockShipments.unshift(toMockShipment(nextId, body));
    return HttpResponse.json(null, { status: 201 });
  }),

  // Igual que el backend: responde {status, data:{id, tracking_number, events_total}}.
  http.put(`${BASE_URL}/shipment/:id/update`, async ({ params, request }) => {
    await delay(500);
    const body = (await getJsonBody(request)) as unknown as MockShipment;
    const id = parseInt(getPathId(params), 10);
    const idx = mockShipments.findIndex((s) => s.id === id);
    if (idx < 0) {
      return HttpResponse.json({ detail: `Shipment with ${id} not found` }, { status: 404 });
    }
    const updated = { ...mockShipments[idx], ...body, id } as MockShipment;
    mockShipments[idx] = updated;
    return HttpResponse.json({
      status: "success",
      data: {
        id,
        tracking_number: updated.tracking_number,
        events_total: updated.events?.length ?? 0,
      },
    });
  }),

  // Igual que el backend: borrado lógico, 202 sin cuerpo.
  http.patch(`${BASE_URL}/shipment/:id/delete`, async ({ params }) => {
    await delay(500);
    const id = parseInt(getPathId(params), 10);
    const idx = mockShipments.findIndex((s) => s.id === id);
    if (idx < 0) {
      return HttpResponse.json({ detail: `Shipment with ${id} not found` }, { status: 404 });
    }
    mockShipments.splice(idx, 1);
    return HttpResponse.json(null, { status: 202 });
  }),

  // SFTP
  http.get(`${BASE_URL}/sftp/connection`, async ({ request }) => {
    await delay(300);
    const url = new URL(request.url);
    const clientId = parseInt(url.searchParams.get("client_id") || "0", 10);
    const config = mockSftpConfigs.find((c) => c.idClient === clientId);
    return HttpResponse.json(config ?? null);
  }),

  http.post(`${BASE_URL}/sftp/create`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const newConfig: MockSftpConfig = {
      id: mockSftpConfigs.length + 1,
      ...body,
      is_active: true,
    } as MockSftpConfig;
    mockSftpConfigs.push(newConfig);
    return HttpResponse.json(newConfig);
  }),

  http.put(`${BASE_URL}/sftp/update/:id`, async ({ params, request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const id = parseInt(getPathId(params), 10);
    const idx = mockSftpConfigs.findIndex((c) => c.id === id);
    if (idx >= 0) {
      mockSftpConfigs[idx] = {
        ...mockSftpConfigs[idx],
        ...body,
      } as MockSftpConfig;
      return HttpResponse.json(mockSftpConfigs[idx]);
    }
    return HttpResponse.json({ detail: "Not found" }, { status: 404 });
  }),

  http.delete(`${BASE_URL}/sftp/delete/:id`, async ({ params }) => {
    await delay(500);
    const id = parseInt(getPathId(params), 10);
    const idx = mockSftpConfigs.findIndex((c) => c.id === id);
    if (idx >= 0) {
      const deleted = mockSftpConfigs.splice(idx, 1)[0];
      return HttpResponse.json({ id: deleted.id, is_active: false });
    }
    return HttpResponse.json({ detail: "Not found" }, { status: 404 });
  }),

  http.get(`${BASE_URL}/sftp/sends`, async ({ request }) => {
    await delay(300);
    const url = new URL(request.url);
    const clientId = url.searchParams.get("client_id");
    let results = mockSftpSends;
    if (clientId) {
      results = results.filter((s) => s.client_id === parseInt(clientId, 10));
    }
    return HttpResponse.json(results);
  }),

  http.post(`${BASE_URL}/sftp/resend`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const sendIds = (body.send_ids ?? []) as number[];
    const results = mockSftpSends
      .filter((s) => sendIds.includes(s.id))
      .map((s) => ({ ...s, status: "sent" as const }));
    return HttpResponse.json(results);
  }),

  // Units
  http.get(`${BASE_URL}/unit`, async () => {
    await delay(300);
    const driverList = mockEmployees
      .filter((e) => e.employeeType === "operador")
      .map((e) => {
        const assginedUnit = mockUnits.find((u) => u.driver_id === e.id);

        return {
          id: assginedUnit?.id,
          plates: assginedUnit?.plates,
          unitNumber: assginedUnit?.unitNumber,
          typeUnit: assginedUnit?.typeUnit,
          status: assginedUnit?.status,
          tag: assginedUnit?.tag,
          driverId: e.id,
          driverName: `${e.firstName} ${e.lastName}`,
        };
      });
    return HttpResponse.json(driverList);
  }),

  http.post(`${BASE_URL}/unit/create`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const newUnit: MockUnit = {
      id: mockUnits.length + 1,
      ...body,
      is_active: true,
    } as MockUnit;
    mockUnits.push(newUnit);
    return HttpResponse.json(newUnit);
  }),

  http.put(`${BASE_URL}/unit/update/:id`, async ({ params, request }) => {
    await delay(500);
    const body = await getJsonBody(request);

    const id = parseInt(getPathId(params), 10);

    const idx = mockUnits.findIndex((u) => u.id === id);

    if (idx >= 0) {
      mockUnits[idx] = { ...mockUnits[idx], ...body } as MockUnit;
<<<<<<< HEAD
      console.log(mockUnits[idx]);
=======
>>>>>>> feature/migrate-types-to-fastapi
      return HttpResponse.json(mockUnits[idx]);
    }
    return HttpResponse.json({ detail: "Not found" }, { status: 404 });
  }),

  http.post(`${BASE_URL}/unit/:id/assign`, async ({ params, request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    return HttpResponse.json({
      unit_id: parseInt(getPathId(params), 10),
      driver_id: (body.driverId ?? 0) as number,
      assigned_at: new Date().toISOString(),
    });
  }),

  http.post(`${BASE_URL}/unit/:id/release`, async () => {
    await delay(500);
    return HttpResponse.json({ detail: "Unit released" });
  }),

<<<<<<< HEAD
  http.get(`${BASE_URL}/unit/:id/history`, async ({ params }) => {
    await delay(300);
    const unitId = parseInt(getPathId(params), 10);
=======
  http.get(`${BASE_URL}/unit/:id/history`, async () => {
    await delay(300);
>>>>>>> feature/migrate-types-to-fastapi
    return HttpResponse.json([
      {
        id: 1,
        driver_id: 1,
        driverName: mockEmployees[0].firstName,
        assignedAt: "2026-01-01T10:00:00Z",
        releasedAt: "2026-01-15T10:00:00Z",
      },
      {
        id: 2,
        driver_id: 2,
        driverName: mockEmployees[1].firstName,
        assignedAt: "2026-01-16T10:00:00Z",
        releasedAt: null,
      },
    ]);
  }),

  // Employees
  http.get(`${BASE_URL}/employees`, async ({ request }) => {
    await delay(300);
    const url = new URL(request.url);
    const page = parseInt(url.searchParams.get("page") || "1", 10);
    const limit = parseInt(url.searchParams.get("limit") || "10", 10);
    return HttpResponse.json({
      data: mockEmployees,
      page,
      limit,
      totalRecords: mockEmployees.length,
      hasNextPage: false,
    });
  }),

  http.get(`${BASE_URL}/employees/operators`, async () => {
    await delay(300);
    const operdadorWithUnit = mockEmployees
      .filter((e) => e.employeeType === "operador")
      .map((e) => {
        const assginedUnit = mockUnits.find((u) => u.driver_id === e.id);

        return {
          id: e.id,
          firstName: `${e.firstName} ${e.lastName}`,
          unit: assginedUnit ? assginedUnit.unitNumber : undefined,
          typeUnit: assginedUnit?.typeUnit,
        };
      });
    return HttpResponse.json(operdadorWithUnit);
  }),

  http.get(
    `${BASE_URL}/employees/:id`,
    async ({ params, request: _request }) => {
      await delay(300);
      const id = parseInt(getPathId(params), 10);
      const emp = mockEmployees.find((e) => e.id === id);
      if (emp) {
<<<<<<< HEAD
        return HttpResponse.json({ data: emp });
=======
        return HttpResponse.json(emp);
>>>>>>> feature/migrate-types-to-fastapi
      }
      return HttpResponse.json({ detail: "Not found" }, { status: 404 });
    },
  ),

<<<<<<< HEAD
=======
  http.put(`${BASE_URL}/employees/:id`, async ({ params, request }) => {
    await delay(500);
    const id = parseInt(getPathId(params), 10);
    const idx = mockEmployees.findIndex((e) => e.id === id);
    if (idx < 0) {
      return HttpResponse.json({ detail: "Empleado no encontrado" }, { status: 404 });
    }
    const body = await getJsonBody(request);
    mockEmployees[idx] = { ...mockEmployees[idx], ...body, id } as MockEmployee;
    return HttpResponse.json(mockEmployees[idx]);
  }),

>>>>>>> feature/migrate-types-to-fastapi
  http.post(`${BASE_URL}/employees/create`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    const newEmp: MockEmployee = {
      id: mockEmployees.length + 1,
      ...body,
    } as MockEmployee;
    mockEmployees.push(newEmp);
    return HttpResponse.json(newEmp);
  }),

  // Event stream / SSE mock// Replace your current /events/stream handler with this:
  http.get(`${BASE_URL}/events/stream`, () => {
    const encoder = new TextEncoder();
    const stream = new ReadableStream({
      start(controller) {
        // Send an SSE comment heartbeat to keep connection open without triggering notifications
        controller.enqueue(encoder.encode(": keep-alive\n\n"));

        // Keep stream alive
        const timer = setInterval(() => {
          controller.enqueue(encoder.encode(": keep-alive\n\n"));
        }, 15000);

        return () => clearInterval(timer);
      },
    });

    return new HttpResponse(stream, {
      headers: {
        "Content-Type": "text/event-stream",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
      },
    });
  }),

  // System
  http.get(`${BASE_URL}/system/config`, async () => {
    await delay(300);
    return HttpResponse.json({ scac: "BCRS" });
  }),

  http.put(`${BASE_URL}/system/config`, async ({ request }) => {
    await delay(500);
    const body = await getJsonBody(request);
    return HttpResponse.json({ scac: body.scac ?? "" });
  }),

  // Update
  http.get(`${BASE_URL}/api/v1/check`, async () => {
    await delay(300);
    return HttpResponse.json({
      update_available: false,
      version: "1.0.0",
      type: "optional",
      url: "",
      mandatory: false,
    });
  }),
];

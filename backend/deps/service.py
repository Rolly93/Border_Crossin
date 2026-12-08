from collections.abc import Callable
from typing import Annotated, Protocol, TypeVar

from fastapi import Depends
from sqlalchemy.orm import Session

from database import get_db
from integrations.deps.aws_dep import LambdaClientDep
from repository.system_config_repository import SystemConfigRepository
from utility.app_error_service import AppErrorService
from utility.cliente_service import ClienteService
from utility.employee_service import EmployeeService
from utility.reference_rule_service import ReferenceRuleService
from utility.sftp_config_service import SftpConfigService
from utility.sftp_send_service import SftpSendService
from utility.shipment_service import ShipmentService
from utility.unit_service import UnitService
from utility.user_service import UserService

DBSession = Annotated[Session, Depends(dependency=get_db)]


class ServiceProtocol(Protocol):
    def __init__(self, db: DBSession) -> None: ...


T = TypeVar("T", bound=ServiceProtocol)


def get_service(service_class: type[T]) -> Callable[[DBSession], T]:
    """A single generic factory that replaces all individual get_*_service functions."""

    def _dependency(db: DBSession) -> T:
        return service_class(db=db)

    return _dependency


def get_shipment_service(db: DBSession, aws_client: LambdaClientDep) -> ShipmentService:
    return ShipmentService(db=db, aws_client=aws_client)


<<<<<<< HEAD
=======
def get_employee_service(db: DBSession, aws_client: LambdaClientDep) -> EmployeeService:
    # Con AWS, el alta de usuarios respeta el límite contratado (max_users).
    return EmployeeService(db=db, aws_client=aws_client)


>>>>>>> feature/migrate-types-to-fastapi
ShipmentSvc = Annotated[ShipmentService, Depends(get_shipment_service)]
UserSvc = Annotated[
    UserService, Depends(dependency=get_service(service_class=UserService))
]
ClientSvc = Annotated[
    ClienteService, Depends(dependency=get_service(service_class=ClienteService))
]
<<<<<<< HEAD
EmployeeSvc = Annotated[
    EmployeeService, Depends(dependency=get_service(service_class=EmployeeService))
]
=======
EmployeeSvc = Annotated[EmployeeService, Depends(get_employee_service)]
>>>>>>> feature/migrate-types-to-fastapi
SftpServiceConfigSvc = Annotated[
    SftpConfigService, Depends(get_service(SftpConfigService))
]
UnitSvc = Annotated[
    UnitService, Depends(dependency=get_service(service_class=UnitService))
]
SftpServiceSend = Annotated[SftpSendService, Depends(get_service(SftpSendService))]

SystemConfigService = Annotated[
    SystemConfigRepository, Depends(get_service(SystemConfigRepository))
]
ReferenceRuleSvc = Annotated[
    ReferenceRuleService, Depends(get_service(ReferenceRuleService))
]
AppErrorSvc = Annotated[AppErrorService, Depends(get_service(AppErrorService))]

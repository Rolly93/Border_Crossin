<<<<<<< HEAD
from schema.xml_file_schema import BaseXMLTransformer, ExpeditorsXMLService


=======
from schema.shipment_shcema import TypeOperation
from schema.xml_file_schema import BaseXMLTransformer, ExpeditorsXMLService


# Por ahora no se envía XML de southbound. Para activarlo, agregar aquí la operación y
# permitir su referencia (12B) en ExpeditorsXMLService.validate_reference.
XML_OPERATIONS = {TypeOperation.NORTHBOUND}


def sends_xml(type_operation: str) -> bool:
    return type_operation.strip().lower() in XML_OPERATIONS


>>>>>>> feature/migrate-types-to-fastapi
class XMLServiceFactory:
    @staticmethod
    def get_xml_service(client_identifier: str) -> BaseXMLTransformer:
        client_key = client_identifier.lower().strip()

        if "expeditors" in client_key:
            return ExpeditorsXMLService()

        else:
            raise ValueError(
                f"No XML generator configured for client: {client_identifier}"
            )

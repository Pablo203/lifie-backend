from ..models import Vat

class VatService:
    def __init__(self):
        pass

    def get_vats(self):
        return Vat.objects.all().order_by('rate_numerical')
    
    def get_vat_by_id(self, vat_id: str) -> Vat:
        return Vat.objects.get(id=vat_id)
    
    def get_vat_by_id_or_none(self, vat_id: str) -> Vat | None:
        vat = None
        try:
            vat = VatService().get_vat_by_id(vat_id)
        except Vat.DoesNotExist as ex:
            pass
        return vat
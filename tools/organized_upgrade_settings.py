"""Both exact versions support styles 1–8; preserve all eight settings in either direction."""
from minimal_upgrade_settings import Settings as PreviousSettings


class Settings(PreviousSettings):
    STYLES = (None,) + tuple(('%d\n' % i).encode().hex() for i in range(1, 9))

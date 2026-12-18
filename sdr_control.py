
class SDRControl:
    def __init__(self):
        self.power_enabled = False

    def set_power(self, enabled: bool):
        self.power_enabled = enabled
        return True

    def get_power(self) -> bool:
        return self.power_enabled

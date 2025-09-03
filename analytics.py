from output_enum import ProviderInfo
from collections.abc import Sized

class overall_count:
    def __init__(self, value: list[ProviderInfo]):
        self.value = value

    def _is_empty(self, val) -> bool:
        # Determine if a value should be considered "empty"
        if val is None:
            # None is empty
            return True
        if isinstance(val, str):
            # Normalize string: strip whitespace and lowercase
            s = val.strip().lower()
            # Check for 'not found' or empty string
            if s == 'not found' or s == '':
                return True
            # Redundant check; s already tested above
            return s == '' or s == 'not found'
        if isinstance(val, Sized):
            # For containers (lists, dicts, etc.), empty if length is 0
            return len(val) == 0
        # Other types are treated as not empty by default
        return False

    def find_mtpy_num(self, idx) -> int:
        # Count how many fields are empty
        return sum(1 for val in self.value[idx].model_dump().values() if self._is_empty(val))
    def find_which_mpty(self, idx) -> int:
        # List the names of fields that are empty
        return [name for name, val in self.value[idx].model_dump().items() if self._is_empty(val)]
    def calculate_percent(self, idx):
        # Compute percentage of filled fields
        total_fields = len(self.value[idx].model_dump())
        filled_fields = total_fields - self.find_mtpy_num(idx)
        return (filled_fields / total_fields) * 100

    def averge_percent(self):
        # Compute average filled-percentage across multiple instances
        value = self.value
        if not value:
            return 0.0

        total_percent = sum(self.calculate_percent(i) for i in range(len(self.value)))

        return total_percent / len(self.value)
    def most_often_empty_fields(self):
        provider_info_dict = {
        'provider_name': {'amount': 0, 'out of': 0},
        'contact_info': {'amount': 0, 'out of': 0},
        'payment_info': {'amount': 0, 'out of': 0},
        'request_type': {'amount': 0, 'out of': 0},
        'operation_hours': {'amount': 0, 'out of': 0},
        'link_to_page': {'amount': 0, 'out of': 0},
        'state': {'amount': 0, 'out of': 0},
        'mailing_address': {'amount': 0, 'out of': 0},
        'deposit_info': {'amount': 0, 'out of': 0},
        'payment_options': {'amount': 0, 'out of': 0},
        'additional_scraping_links': {'amount': 0, 'out of': 0},
        'requirements': {'amount': 0, 'out of': 0},
        'service_territory': {'amount': 0, 'out of': 0}
        }
        for i in provider_info_dict:
            provider_info_dict[i]['out of'] = len(self.value)
        for i in range(len(self.value)):
            empty_fields = self.find_which_mpty(i)
            for field in empty_fields:
                if field in provider_info_dict:
                    provider_info_dict[field]['amount'] += 1
        sorted_provider_info = sorted(provider_info_dict.items(), key=lambda item: item[1]['amount'], reverse=True)
        return sorted_provider_info

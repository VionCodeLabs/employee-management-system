from services.permission_service import PermissionService
from services.session_context import get_actor
import re
from pathlib import Path


class CompanyService:
    def __init__(self, database, repository):
        self.database = database
        self.repository = repository

    def get_company(self):
        return self.repository.get_company() or {
            key: '' for key in (
                'company_name', 'registration_number', 'email', 'phone',
                'address', 'website', 'logo_path'
            )
        }

    def save_company(self, data):
        PermissionService.require(get_actor(), "settings.company.manage")
        fields = ('company_name', 'registration_number', 'email',
                  'phone', 'address', 'website', 'logo_path')
        cleaned = {key: str(data.get(key) or '').strip() for key in fields}
        if not cleaned['company_name']:
            raise ValueError('Company Name is required.')
        if len(cleaned['company_name']) > 150:
            raise ValueError('Company Name is too long.')
        if cleaned['email'] and not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', cleaned['email']):
            raise ValueError('Enter a valid company email.')
        if cleaned['website'] and not cleaned['website'].startswith(('https://', 'http://')):
            raise ValueError('Website must begin with https:// or http://.')
        if cleaned['logo_path'] and not Path(cleaned['logo_path']).is_file():
            raise ValueError('Selected logo file was not found.')
        with self.database.transaction():
            self.repository.save_company(cleaned)
        return cleaned

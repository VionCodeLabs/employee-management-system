"""Central RBAC policy for Employee Management System.

GUI checks are usability only. Sensitive service methods must separately
call require() before reading or writing data.
"""

class PermissionDenied(PermissionError):
    pass


class PermissionService:
    ROLE_PERMISSIONS = {
        'ADMIN': {'*'},
        'HR_MANAGER': {
            'dashboard.view', 'employees.view', 'employees.manage',
            'departments.view', 'departments.manage',
            'attendance.view', 'attendance.manage',
            'movements.view', 'movements.manage',
            'reports.hr', 'appearance.manage',
        },
        'ACCOUNTANT': {
            'dashboard.view', 'employees.view', 'departments.view',
            'attendance.view', 'movements.view',
            'salaries.view', 'salaries.manage',
            'reports.salary', 'appearance.manage',
        },
        'VIEWER': {
            'dashboard.view', 'employees.view', 'departments.view',
            'attendance.view', 'movements.view',
            'reports.hr', 'appearance.manage',
        },
    }

    NAV_PERMISSIONS = {
        'Dashboard': 'dashboard.view',
        'Employees': 'employees.view',
        'Departments': 'departments.view',
        'Attendance': 'attendance.view',
        'Movements': 'movements.view',
        'Salaries': 'salaries.view',
        'Reports': 'reports.hr',
        'Settings': 'appearance.manage',
    }

    @classmethod
    def allowed(cls, actor, permission):
        if not actor or not isinstance(actor, dict):
            return False
        role = actor.get('role')
        grants = cls.ROLE_PERMISSIONS.get(role, set())
        return '*' in grants or permission in grants

    @classmethod
    def require(cls, actor, permission):
        if not cls.allowed(actor, permission):
            raise PermissionDenied(f'Permission denied: {permission}')

    @classmethod
    def can_open(cls, actor, page):
        if page == 'Reports':
            return (cls.allowed(actor, 'reports.hr') or
                    cls.allowed(actor, 'reports.salary'))
        permission = cls.NAV_PERMISSIONS.get(page)
        return bool(permission and cls.allowed(actor, permission))

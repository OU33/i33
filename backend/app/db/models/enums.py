from enum import Enum


class RoleEnum(str, Enum):
    admin = "admin"
    accountant = "accountant"
    viewer = "viewer"


class AuditActionEnum(str, Enum):
    register = "register"
    login = "login"
    refresh = "refresh"
    logout = "logout"
    invitation_created = "invitation_created"
    invitation_accepted = "invitation_accepted"
